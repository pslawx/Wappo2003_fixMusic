#!/usr/bin/env python3
"""
Patcher automatizado para redirecionar a reprodução de áudio da API proprietária
Siemens (com.siemens.mp.media) para a API padrão do Java ME (javax.microedition.media)
em JARs J2ME compatíveis (ex.: Wappo 1).
"""

import argparse
import os
import shutil
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path


DEFAULT_REPLACEMENTS = [
    ("com/siemens/mp/media/Manager", "javax/microedition/media/Manager"),
    ("com/siemens/mp/media/Player", "javax/microedition/media/Player"),
    ("Lcom/siemens/mp/media/Player;", "Ljavax/microedition/media/Player;"),
    (
        "(Ljava/lang/String;)Lcom/siemens/mp/media/Player;",
        "(Ljava/lang/String;)Ljavax/microedition/media/Player;",
    ),
]


def utf8_entry(value: str) -> bytes:
    encoded = value.encode("utf-8")
    return b"\x01" + len(encoded).to_bytes(2, "big") + encoded


def patch_class_bytes(class_data: bytes, locator: str) -> bytes:
    replacements = list(DEFAULT_REPLACEMENTS) + [("start.mid", locator)]
    patched = class_data

    for old_str, new_str in replacements:
        old_bytes = utf8_entry(old_str)
        new_bytes = utf8_entry(new_str)
        if old_bytes not in patched:
            raise ValueError(
                f"Entrada UTF-8 não encontrada no Constant Pool: {old_str!r}"
            )
        patched = patched.replace(old_bytes, new_bytes, 1)

    return patched


def update_manifest_midp(manifest_path: Path) -> bool:
    if not manifest_path.exists():
        return False

    content = manifest_path.read_text(encoding="utf-8", errors="replace")
    lines = content.splitlines(keepends=True)
    changed = False
    new_lines = []

    for line in lines:
        if line.startswith("MicroEdition-Profile:") and "MIDP-1.0" in line:
            new_lines.append(line.replace("MIDP-1.0", "MIDP-2.0"))
            changed = True
        else:
            new_lines.append(line)

    if changed:
        manifest_path.write_text("".join(new_lines), encoding="utf-8")
    return changed


def verify_with_javap(class_file: Path) -> None:
    javap_bin = shutil.which("javap")
    if not javap_bin:
        print("[aviso] 'javap' não encontrado no PATH; pulando validação de bytecode.")
        return

    result = subprocess.run(
        [javap_bin, "-c", "-p", str(class_file)],
        capture_output=True,
        text=True,
        check=False,
    )
    if result.returncode != 0:
        raise RuntimeError(
            f"'javap' falhou ao validar {class_file.name}:\n{result.stderr.strip()}"
        )
    print("[ok] Bytecode validado com sucesso via 'javap'.")


def repack_jar(source_dir: Path, output_jar: Path) -> None:
    output_jar.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(output_jar, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for root, dirs, files in os.walk(source_dir):
            dirs.sort()
            files.sort()
            for filename in files:
                full_path = Path(root) / filename
                rel_path = full_path.relative_to(source_dir).as_posix()
                zf.write(full_path, arcname=rel_path)


def process_jar(
    input_jar: Path,
    output_jar: Path,
    target_class: str = "a/a/a/a/e.class",
    locator: str = "resource://start.mid",
    upgrade_midp: bool = True,
) -> None:
    if not input_jar.is_file():
        raise FileNotFoundError(f"Arquivo JAR de entrada não encontrado: {input_jar}")

    with tempfile.TemporaryDirectory(prefix="j2me_midi_patch_") as tmp_dir:
        work_dir = Path(tmp_dir)

        with zipfile.ZipFile(input_jar, "r") as zf:
            zf.extractall(work_dir)

        class_path = work_dir / Path(target_class)
        if not class_path.is_file():
            raise FileNotFoundError(
                f"Classe alvo '{target_class}' não encontrada dentro do JAR."
            )

        original_bytes = class_path.read_bytes()
        patched_bytes = patch_class_bytes(original_bytes, locator=locator)
        class_path.write_bytes(patched_bytes)
        print(f"[ok] Patch aplicado em '{target_class}' com locator {locator!r}.")

        verify_with_javap(class_path)

        if upgrade_midp:
            manifest_path = work_dir / "META-INF" / "MANIFEST.MF"
            if update_manifest_midp(manifest_path):
                print("[ok] META-INF/MANIFEST.MF atualizado de MIDP-1.0 para MIDP-2.0.")

        repack_jar(work_dir, output_jar)
        print(f"[ok] JAR remontado com sucesso em: {output_jar}")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Extrai um JAR J2ME, aplica patch de áudio MMAPI no .class e remonta o JAR."
    )
    parser.add_argument("input_jar", type=Path, help="Caminho para o arquivo .jar original")
    parser.add_argument(
        "-o",
        "--output",
        type=Path,
        default=None,
        help="Caminho do .jar de saída (padrão: <nome>_patched.jar ao lado do original)",
    )
    parser.add_argument(
        "-c",
        "--class-path",
        default="a/a/a/a/e.class",
        help="Caminho interno da classe alvo dentro do JAR (padrão: a/a/a/a/e.class)",
    )
    parser.add_argument(
        "-l",
        "--locator",
        default="resource://start.mid",
        help="Locator passado ao Manager.createPlayer (padrão: resource://start.mid)",
    )
    parser.add_argument(
        "--no-upgrade-midp",
        action="store_true",
        help="Não altera MicroEdition-Profile de MIDP-1.0 para MIDP-2.0 no MANIFEST.MF",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    output_jar = args.output
    if output_jar is None:
        output_jar = args.input_jar.with_name(f"{args.input_jar.stem}_patched.jar")

    try:
        process_jar(
            input_jar=args.input_jar,
            output_jar=output_jar,
            target_class=args.class_path,
            locator=args.locator,
            upgrade_midp=not args.no_upgrade_midp,
        )
    except Exception as exc:
        print(f"[erro] {exc}", file=sys.stderr)
        return 1

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
