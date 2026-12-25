# Accessibility

Plain language, keyboard use, no reliance on colour to play, alt text for
images, and captions or transcripts for video. Open an issue if you hit a
barrier.

- Set `NO_COLOR` or pass `--no-colour` (`--no-color`) to disable ANSI colour
  in the launcher and built-in games. `TERM=dumb` also disables colour.
  Separately launched games and GUI apps have their own display settings.
- Solitaire always uses line input. Minesweeper and 2048 fall back to typed
  commands when curses is unavailable, cannot run, or input or output is
  redirected. See [Playing](wiki/Playing.md#built-in-game-controls) for controls.
- Snake and Falling Blocks have no line mode. They require curses and
  interactive input and output. They reject `TERM=dumb` and, outside Windows,
  an unset or empty `TERM`.
