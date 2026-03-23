"""CLI entry point for the healthcare voice platform.

Supports three modes:
  - voice:    Realtime API voice loop (speech-to-speech over WebSocket)
  - text:     Text-only chat mode (no mic required)
  - workflow:  Run pre-built multi-step workflows
"""

from __future__ import annotations

import argparse
import asyncio
import os
import queue
import sys
import threading

from dotenv import load_dotenv


def _text_loop(orchestrator: Orchestrator) -> None:
    """Text-only chat loop using Runner.run_sync — no microphone required."""
    print("\n=== Healthcare Voice Platform (Text Mode) ===")
    print("Type your message and press Enter. Type 'q' to quit.\n")

    while True:
        try:
            text = input("You: ").strip()
        except (EOFError, KeyboardInterrupt):
            break
        if text.lower() in {"q", "quit", "exit"}:
            break
        if not text:
            continue

        print("Thinking...")
        try:
            response = orchestrator.run_text(text)
        except Exception as e:
            print(f"Error: {e}")
            continue
        print(f"Assistant: {response}\n")


async def _voice_loop(orchestrator: Orchestrator) -> None:
    """Realtime API voice loop — speech-to-speech over a single WebSocket.

    Half-duplex: mic is muted while the agent speaks to prevent acoustic echo
    from triggering the VAD. Mic re-enables on the SDK's ``audio_end`` event
    (agent finished speaking) or ``audio_interrupted`` (server-side interrupt).
    """
    import signal
    import numpy as np
    import sounddevice as sd

    settings = orchestrator._settings
    sample_rate = settings.sample_rate

    print("\n=== Healthcare Voice Platform (Voice Mode) ===")
    print("Using OpenAI Realtime API — just start speaking.")
    print("The agent uses semantic voice activity detection.")
    print("Press Ctrl+C to quit.\n")

    runner, agent = orchestrator.build_realtime_session()

    shutdown = asyncio.Event()
    loop = asyncio.get_running_loop()
    loop.add_signal_handler(signal.SIGINT, shutdown.set)

    play_q: queue.Queue[bytes | None] = queue.Queue()
    mic_live = True
    playback_done = threading.Event()
    playback_done.set()
    mic_stream: sd.InputStream | None = None
    speaker_stream: sd.RawOutputStream | None = None
    session = None

    def _cleanup():
        play_q.put(None)
        try:
            if mic_stream is not None:
                mic_stream.stop()
                mic_stream.close()
        except Exception:
            pass
        try:
            if speaker_stream is not None:
                speaker_stream.stop()
                speaker_stream.close()
        except Exception:
            pass

    try:
        session = await runner.run()
    except Exception as exc:
        print(f"Failed to connect: {exc}")
        return

    try:
        async with session:
            speaker_stream = sd.RawOutputStream(
                samplerate=sample_rate, channels=1, dtype=np.int16,
            )

            def _player():
                nonlocal mic_live
                speaker_stream.start()
                while True:
                    chunk = play_q.get()
                    if chunk is None:
                        break
                    playback_done.clear()
                    try:
                        speaker_stream.write(np.frombuffer(chunk, dtype=np.int16))
                    except Exception:
                        pass
                    if play_q.empty():
                        import time
                        time.sleep(0.3)
                        if play_q.empty():
                            playback_done.set()
                            mic_live = True

            player_thread = threading.Thread(target=_player, daemon=True)
            player_thread.start()

            def _mic_callback(indata, frames, time_info, status):
                if mic_live and not shutdown.is_set():
                    asyncio.run_coroutine_threadsafe(
                        _send_audio(bytes(indata)), loop,
                    )

            async def _send_audio(data: bytes):
                try:
                    await session.send_audio(data)
                except Exception:
                    pass

            mic_stream = sd.InputStream(
                samplerate=sample_rate, channels=1, dtype=np.int16,
                callback=_mic_callback,
                blocksize=int(sample_rate * 0.02),
            )
            mic_stream.start()

            print("Listening... (speak naturally, Ctrl+C to stop)\n")

            async def _event_loop():
                nonlocal mic_live
                async for event in session:
                    if event.type == "audio":
                        mic_live = False
                        play_q.put(event.audio.data)

                    elif event.type == "audio_end":
                        pass

                    elif event.type == "audio_interrupted":
                        while not play_q.empty():
                            try:
                                play_q.get_nowait()
                            except queue.Empty:
                                break
                        mic_live = True

                    elif event.type == "agent_start":
                        agent_name = getattr(event, "agent", None)
                        if agent_name:
                            print(f"  [{agent_name.name}]")

                    elif event.type == "history_updated":
                        for item in getattr(event, "items", []):
                            role = getattr(item, "role", "")
                            text = ""
                            if hasattr(item, "content"):
                                for part in item.content:
                                    if hasattr(part, "transcript"):
                                        text = part.transcript
                                    elif hasattr(part, "text"):
                                        text = part.text
                            if text:
                                label = "You" if role == "user" else "Assistant"
                                print(f"  {label}: {text}")

                    elif event.type == "error":
                        print(f"  Error: {event}")

            event_task = asyncio.create_task(_event_loop())
            await shutdown.wait()
            event_task.cancel()
            try:
                await event_task
            except asyncio.CancelledError:
                pass
            print("\nStopping...")

    except Exception as exc:
        if not shutdown.is_set():
            print(f"  Session error: {exc}")
    finally:
        _cleanup()
        loop.remove_signal_handler(signal.SIGINT)

    print("\nVoice session ended.")


def _workflow_mode(orchestrator) -> None:
    """Run a pre-built workflow interactively."""
    print("\n=== Healthcare Voice Platform (Workflow Mode) ===")
    print("Available workflows:")
    print("  1. Denial Resolution")
    print("  2. New Patient Onboarding")
    print("  q. Quit\n")

    choice = input("Select workflow> ").strip()

    if choice == "1":
        claim_id = input("Enter claim ID (e.g. CLM-2025-002): ").strip()
        if not claim_id:
            print("Claim ID required.")
            return
        workflow = type(orchestrator).build_denial_resolution_workflow(claim_id)
        print(f"\nRunning workflow: {workflow.name}")
        print(f"Steps: {len(workflow.steps)}\n")
        result = asyncio.run(orchestrator.run_workflow(workflow))
        for i, step in enumerate(result.steps):
            print(f"\n--- Step {i + 1}: {step.description} ---")
            print(f"Status: {step.status}")
            if step.result:
                print(f"Result:\n{step.result}")
            if step.error:
                print(f"Error: {step.error}")

    elif choice == "2":
        member_id = input("Enter member ID (e.g. ABC123456): ").strip()
        payer_name = input("Enter payer name (e.g. Aetna): ").strip()
        if not member_id or not payer_name:
            print("Member ID and payer name required.")
            return
        workflow = type(orchestrator).build_new_patient_onboarding_workflow(member_id, payer_name)
        print(f"\nRunning workflow: {workflow.name}")
        print(f"Steps: {len(workflow.steps)}\n")
        result = asyncio.run(orchestrator.run_workflow(workflow))
        for i, step in enumerate(result.steps):
            print(f"\n--- Step {i + 1}: {step.description} ---")
            print(f"Status: {step.status}")
            if step.result:
                print(f"Result:\n{step.result}")
            if step.error:
                print(f"Error: {step.error}")
    else:
        print("Exiting.")


def main() -> None:
    parser = argparse.ArgumentParser(
        prog="hvp",
        description="Healthcare Voice Platform — AI voice agents for healthcare operations",
    )
    parser.add_argument(
        "--mode",
        type=str,
        choices=["voice", "text", "workflow"],
        default="text",
        help="Interaction mode (default: text)",
    )
    args = parser.parse_args()

    if os.path.exists(".env"):
        load_dotenv()

    print("Loading agent framework (this may take a moment on first run)...")

    from .settings import load_settings
    from .agents.orchestrator import Orchestrator

    settings = load_settings()
    os.environ.setdefault("OPENAI_API_KEY", settings.openai_api_key)

    orchestrator = Orchestrator(settings)
    print("Ready.\n")

    if args.mode == "voice":
        asyncio.run(_voice_loop(orchestrator))
    elif args.mode == "text":
        _text_loop(orchestrator)
    elif args.mode == "workflow":
        _workflow_mode(orchestrator)

    print("Goodbye.")


if __name__ == "__main__":
    main()
