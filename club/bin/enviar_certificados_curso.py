#!/usr/bin/env python3
"""Correo personalizado con el certificado de un curso y el acceso al Club.

Lee personal/certificados.csv (solo las filas del curso) y arma un HTML
por persona. Por defecto no envía: escribe los HTML y lista los destinatarios.

Uso:
    python3 club/bin/enviar_certificados_curso.py
    python3 club/bin/enviar_certificados_curso.py --prueba tucorreo@gmail.com
    python3 club/bin/enviar_certificados_curso.py --prueba tucorreo@gmail.com --correo ana@correo.com
    python3 club/bin/enviar_certificados_curso.py --enviar
"""

from __future__ import annotations

import argparse
import csv
import html
import json
import re
import sys
from pathlib import Path

import config

CLUB_DIR = Path(__file__).resolve().parents[1]
REPO = CLUB_DIR.parent
PERSONAL = CLUB_DIR / "personal"
INFO_DIR = Path(config.get_info_dir(str(CLUB_DIR)))
CERTS_CSV = PERSONAL / "certificados.csv"
MEMBERS_JSON = INFO_DIR / "drz-club-members.json"
DRIVE_CERTS = PERSONAL / "ClubDrZAcademy" / "Certificados"
PUBLIC_CERTS = DRIVE_CERTS / "CertificadosPublicos"
SITE = "https://drz-academy.github.io"
CLUB_URL = f"{SITE}/club/"
BANNER = f"{SITE}/cursos/circulo-latino/images/header.png"
LOGO = f"{SITE}/assets/DrZ-Logos/logo-firma.webp"
INSTRUCCIONES = (
    "https://docs.google.com/presentation/d/e/2PACX-1vQVNMBEtAM1VrfsWUXvlKbHUkwMQNS3sNG1caNEcqJ6ZJgW1XDka6eOvlT6YBS3LiYmNogTnkTtFd2D/pub"
    "?start=true&loop=true&delayms=3000"
)
CURSO_NOMBRE = {
    "circulo_latino": "Círculo Latino – Ciclo 1",
}


def digits(value: str) -> str:
    return re.sub(r"\D", "", str(value or ""))


def load_members() -> dict[str, dict]:
    if not MEMBERS_JSON.is_file():
        return {}
    by_doc = {}
    for member in json.loads(MEMBERS_JSON.read_text(encoding="utf-8")):
        doc = digits(member.get("documento"))
        if doc:
            by_doc[doc] = member
    return by_doc


def load_people(curso_id: str) -> list[dict]:
    if not CERTS_CSV.is_file():
        raise SystemExit(f"No está {CERTS_CSV}. Genera los enlaces con: make -C club certificados-drive")
    members = load_members()
    people = []
    with CERTS_CSV.open(encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle):
            if str(row.get("curso_id") or "").strip() != curso_id:
                continue
            doc = digits(row.get("documento"))
            member = members.get(doc, {})
            correo = str(member.get("correo") or row.get("correo") or "").strip().split()[0].lower()
            archivo = str(row.get("archivo") or "")
            nombre = str(member.get("nombre") or "").strip()
            if not nombre and archivo:
                nombre = Path(archivo).stem.split("-")[-1].replace("_", " ")
            url = str(row.get("url") or "").strip()
            if not correo or not url:
                continue
            people.append({
                "nombre": nombre or "participante",
                "documento": doc,
                "correo": correo,
                "url": url,
                "archivo": archivo,
                "categoria": str(member.get("categoria") or "").strip(),
            })
    people.sort(key=lambda person: person["nombre"].lower())
    return people


def find_pdf(person: dict, curso_id: str) -> Path | None:
    """Busca el PDF en CertificadosPublicos o en la carpeta del curso."""
    nombre = str(person.get("archivo") or "").strip()
    folders = [PUBLIC_CERTS]
    if DRIVE_CERTS.is_dir():
        folders.extend(
            folder for folder in sorted(DRIVE_CERTS.iterdir())
            if folder.is_dir() and folder.name != "CertificadosPublicos"
        )
    candidates: list[Path] = []
    if nombre:
        for folder in folders:
            candidates.append(folder / nombre)
    doc = person.get("documento") or ""
    if doc:
        for folder in folders:
            candidates.extend(sorted(folder.glob(f"{curso_id}-{doc}-*.pdf")))
    seen: set[str] = set()
    for path in candidates:
        try:
            key = str(path.resolve())
        except OSError:
            key = str(path)
        if key in seen:
            continue
        seen.add(key)
        if path.is_file() and path.stat().st_size > 1000:
            return path
    return None


def correo_html(person: dict, curso_nombre: str) -> str:
    nombre = html.escape(person["nombre"])
    documento = html.escape(person["documento"])
    correo = html.escape(person["correo"])
    url = html.escape(person["url"], quote=True)
    curso = html.escape(curso_nombre)
    categoria = person.get("categoria") or ""
    categoria_html = ""
    if categoria and categoria.upper() != "SIN CATEGORÍA":
        categoria_html = (
            f"<p>En el Club tu categoría actual es <strong>{html.escape(categoria.title())}</strong>.</p>"
        )
    return f"""<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Tu certificado — {curso}</title>
</head>
<body style="margin:0; padding:0; background:#f4f1ea;">
<div style="max-width:640px; margin:0 auto; font-family:Arial,sans-serif; color:#333; line-height:1.6; background:#ffffff;">

  <div style="text-align:center; background:#ffffff;">
    <a href="{SITE}/cursos/circulo-latino/">
      <img src="{BANNER}" alt="{curso}" style="max-width:100%; height:auto; display:block;">
    </a>
  </div>

  <div style="padding:28px 28px 8px 28px;">
    <h1 style="color:#2c3e50; font-size:22px; margin:0 0 16px 0;">Hola, {nombre}</h1>
    <p>Tu certificado del <strong>{curso}</strong> ya está listo. Gracias por acompañarnos en la grabación de las clases y por compartir este recorrido por la lengua y la cultura latinas.</p>
    <p>Te lo enviamos <strong>adjunto a este correo</strong> (archivo PDF). También puedes abrirlo o guardarlo desde Google Drive:</p>
    <div style="text-align:center; margin:24px 0;">
      <a href="{url}" style="display:inline-block; background-color:#1a73e8; color:#ffffff; text-decoration:none; padding:14px 28px; border-radius:5px; font-weight:bold; font-size:16px;">Abrir mi certificado en Drive</a>
    </div>
    <p style="font-size:14px; color:#555;">Enlace permanente:<br>
      <a href="{url}" style="color:#0056b3;">{url}</a></p>
  </div>

  <div style="padding:8px 28px 24px 28px;">
    <h2 style="color:#2c3e50; font-size:18px; margin:8px 0 12px 0;">Tu acceso al Club Dr. Z Academy</h2>
    <p>El Club reúne a quienes han tomado nuestros cursos. Desde tu página puedes volver a descargar este certificado cuando quieras, ver tu historial y los beneficios de tu categoría.</p>
    {categoria_html}
    <p>Entra con estos datos, los mismos de tu inscripción:</p>
    <ul>
      <li><strong>Cédula:</strong> {documento}</li>
      <li><strong>Correo:</strong> {correo}</li>
    </ul>
    <p>La primera vez crearás una clave. Si la olvidas, la recuperamos a ese mismo correo.</p>
    <p style="text-align:center; margin:18px 0;">
      <a href="{CLUB_URL}" style="display:inline-block; background-color:#fbbc04; color:#202124; text-decoration:none; padding:14px 28px; border-radius:5px; font-weight:bold; font-size:16px;">Entrar al Club</a>
    </p>
    <p style="font-size:14px;">Instrucciones para descargar el certificado desde el Club:<br>
      <a href="{INSTRUCCIONES}" style="color:#0056b3;">Ver la presentación</a></p>
  </div>

  <div style="text-align:center; padding:24px 28px 32px 28px; border-top:1px solid #eee;">
    <p style="margin:0 0 12px 0;">Un abrazo,<br><strong>Jorge I. Zuluaga C.</strong><br>Dr. Z Academy</p>
    <a href="{SITE}/">
      <img src="{LOGO}" alt="Dr. Z Academy" width="150" style="margin-bottom:12px;">
    </a>
    <div>
      <a href="https://instagram.com/dr.zacademy" style="color:#0056b3; text-decoration:none; font-weight:bold;">@dr.zacademy</a>
    </div>
  </div>

</div>
</body>
</html>
"""


def out_dir(curso_id: str) -> Path:
    path = PERSONAL / "certificados-correo" / curso_id
    path.mkdir(parents=True, exist_ok=True)
    return path


def main() -> int:
    parser = argparse.ArgumentParser(description="Correo personalizado con el certificado de un curso")
    parser.add_argument("--curso", default="circulo_latino", help="id del curso en certificados.csv")
    parser.add_argument("--prueba", default="", help="Enviar el HTML a este correo, no al de cada persona")
    parser.add_argument("--correo", default="", help="Solo esta persona")
    parser.add_argument("--enviar", action="store_true", help="Enviar los correos reales (pide confirmación)")
    parser.add_argument("--force", action="store_true", help="Reenviar aunque ya figuren en .enviados.log")
    args = parser.parse_args()

    curso_id = args.curso.strip()
    curso_nombre = CURSO_NOMBRE.get(curso_id, curso_id.replace("_", " "))
    people = load_people(curso_id)
    if args.correo:
        want = args.correo.strip().lower()
        people = [person for person in people if person["correo"] == want]
    if not people:
        print("No hay certificados con enlace para ese curso.")
        return 1

    folder = out_dir(curso_id)
    subject = f"Tu certificado del {curso_nombre} ya está listo"
    messages = []
    missing_pdf = []
    for person in people:
        body = correo_html(person, curso_nombre)
        safe = re.sub(r"[^a-z0-9]+", "-", person["correo"].lower()).strip("-")
        (folder / f"{safe}.html").write_text(body, encoding="utf-8")
        pdf = find_pdf(person, curso_id)
        if not pdf:
            missing_pdf.append(person["nombre"])
        to_addr = args.prueba.strip() or person["correo"]
        attachments = []
        if pdf:
            safe_name = re.sub(r"[^\w.\-@]+", "_", pdf.name, flags=re.UNICODE)
            attachments.append({"path": str(pdf), "filename": safe_name})
        messages.append({
            "to": to_addr,
            "subject": f"[PRUEBA] {subject}" if args.prueba else subject,
            "html": body,
            "unsub": "",
            "attachments": attachments,
            "correo": person["correo"],
            "nombre": person["nombre"],
            "pdf": str(pdf) if pdf else "",
        })

    print(f"Curso: {curso_nombre}")
    print(f"HTML:  {folder}")
    print(f"Personas: {len(messages)}")
    for msg in messages:
        extra = f" → {msg['to']}" if args.prueba else ""
        adj = Path(msg["pdf"]).name if msg["pdf"] else "SIN PDF"
        print(f"  {msg['nombre']} <{msg['correo']}>{extra}  [{adj}]")
    if missing_pdf:
        print(f"\n⚠ Sin PDF adjunto para: {', '.join(missing_pdf)}")

    if not args.enviar and not args.prueba:
        print("\nNo se envió nada. Abre un HTML de la carpeta para ver el modelo.")
        return 0

    sys.path.insert(0, str(REPO / "notify" / "client"))
    from course_notify_gmail import send_gmail_bulk

    if args.enviar and not args.prueba:
        confirm = input(f"\n¿Enviar {len(messages)} correo(s) reales? (y/N): ")
        if confirm.strip().lower() != "y":
            print("Envío cancelado.")
            return 0

    log_path = folder / ".enviados.log"
    if args.enviar and not args.prueba and not args.force and log_path.exists():
        already = {line.strip() for line in log_path.read_text(encoding="utf-8").splitlines() if line.strip()}
        pending = [msg for msg in messages if msg["correo"] not in already]
        skipped = len(messages) - len(pending)
        if skipped:
            print(f"Se saltan {skipped} ya enviados ({log_path.name}).")
        messages = pending
        if not messages:
            print("Nada pendiente. Para reenviar: --enviar --force")
            return 0

    def on_progress(email: str, success: bool, error: str | None):
        if success:
            print(f"  ✓  {email}")
            if args.enviar and not args.prueba:
                with log_path.open("a", encoding="utf-8") as log:
                    log.write(email.strip().lower() + "\n")
        else:
            print(f"  ✗  {email}: {error}")

    sent = send_gmail_bulk(messages=messages, progress_callback=on_progress)
    print(f"\nEnviados: {len(sent)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
