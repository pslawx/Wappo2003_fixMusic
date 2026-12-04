# Wappo2003_fixMusic
Wappo is not playing music on JL-mod? This should fix it

# J2ME MIDI Patcher (`patch_wappo2003_midi.py`)

A Python script that extracts a J2ME `.jar` archive, patches proprietary Siemens media calls (`com.siemens.mp.media`) in the target class to standard Java ME MMAPI (`javax.microedition.media`), optionally updates `MIDP-1.0` to `MIDP-2.0` in the manifest, and repacks the patched `.jar` file.

## Requirements

- **Python 3** (works on Linux, macOS, Windows, or Termux on Android).
- **JDK (`javap`)** *(optional)*: if `javap` is available in your `PATH`, the script automatically validates the patched bytecode after editing the class.

## Basic Usage

Open a terminal in the directory containing `patch_wappo2003_midi.py` and pass the path to your original `.jar` file:

```bash
python patch_wappo2003_midi.py "Wappo 1 (2003).jar"
```

By default, the script creates `<original_name>_patched.jar` in the same folder as the input file, leaving the original archive untouched and cleaning up temporary files automatically.

## Command-Line Options

- `-o`, `--output <path>`: Specify a custom output path for the generated `.jar` (for example, `-o dist/Wappo1_patched.jar`).
- `-c`, `--class-path <internal/path/Class.class>`: Set the internal path of the target class inside the `.jar` (default: `a/a/a/a/e.class`).
- `-l`, `--locator <locator>`: Set the locator string passed to `Manager.createPlayer` (default: `resource://start.mid`). If your emulator expects a leading slash without the scheme, try `-l "/start.mid"`.
- `--no-upgrade-midp`: Keep `MicroEdition-Profile: MIDP-1.0` unchanged in `META-INF/MANIFEST.MF` instead of upgrading it to `MIDP-2.0`.

## Notes & Sharing Guidelines

- **Constant Pool UTF-8 constraints:** Because the patcher replaces UTF-8 entries directly inside the class file's *Constant Pool*, it is designed for compatible classes (such as *Wappo 1*) where the replacement strings match the expected byte layout.
- **Copyright compliance:** Do not distribute copyrighted `.jar` files, ROMs, or game assets in your repository. Share only the script, documentation, and your own code so users can patch their local copies legally and safely.
