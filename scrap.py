import os, csv, re, time, requests
from pathlib import Path

OUT_DIR = Path("cats_commons")
COUNT = 30  # cuántas imágenes quieres
SESSION = requests.Session()
API = "https://commons.wikimedia.org/w/api.php"

OUT_DIR.mkdir(parents=True, exist_ok=True)

def slugify(name: str) -> str:
    name = re.sub(r"^File:", "", name, flags=re.I)
    name = name.replace("_", " ")
    name = re.sub(r"[\s]+", "-", name.strip())
    name = re.sub(r"[^\w\-]", "", name)
    return name.lower().strip("-") or "cat"

def fetch_batch(gcmcontinue=None, limit=20):
    params = {
        "action": "query",
        "format": "json",
        "generator": "categorymembers",
        "gcmtitle": "Category:Cats",
        "gcmnamespace": "6",          # namespace File:
        "gcmtype": "file",
        "gcmlimit": str(limit),
        "prop": "imageinfo",
        "iiprop": "url|extmetadata",  # url + metadatos (autor, licencia)
        "iiurlwidth": "1600",         # pide una versión redimensionada (si hay)
    }
    if gcmcontinue:
        params["gcmcontinue"] = gcmcontinue
    r = SESSION.get(API, params=params, timeout=30)
    r.raise_for_status()
    return r.json()

def pick_url(ii):
    # elige url de descarga (prefiere url normal; sino, thumb)
    if "url" in ii:
        return ii["url"]
    if "thumburl" in ii:
        return ii["thumburl"]
    return None

def main():
    saved = 0
    cont = None
    manifest_path = OUT_DIR / "manifest.csv"
    with open(manifest_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["filename", "title", "author", "license", "source"])

        while saved < COUNT:
            data = fetch_batch(gcmcontinue=cont, limit=min(50, COUNT - saved))
            pages = (data.get("query") or {}).get("pages") or {}
            for _, page in pages.items():
                title = page.get("title", "Cat")
                infos = page.get("imageinfo") or []
                if not infos:
                    continue
                ii = infos[0]
                url = pick_url(ii)
                if not url:
                    continue

                # nombre de archivo local
                base = slugify(title)
                ext = os.path.splitext(url)[1].split("?")[0] or ".jpg"
                out = OUT_DIR / f"{base}{ext}"
                i = 1
                while out.exists():
                    out = OUT_DIR / f"{base}-{i}{ext}"
                    i += 1

                # descarga
                try:
                    resp = SESSION.get(url, timeout=40, stream=True)
                    resp.raise_for_status()
                    with open(out, "wb") as img:
                        for chunk in resp.iter_content(1024 * 64):
                            if chunk:
                                img.write(chunk)
                except Exception as e:
                    print("Error al descargar:", e)
                    continue

                # metadatos (autor/licencia para atribución)
                meta = (ii.get("extmetadata") or {})
                author = (meta.get("Artist") or {}).get("value", "")
                license_name = (meta.get("LicenseShortName") or {}).get("value", "")
                source = (ii.get("descriptionshorturl")
                          or page.get("canonicalurl")
                          or "https://commons.wikimedia.org/wiki/" + title.replace(" ", "_"))

                writer.writerow([out.name, title, author, license_name, source])
                saved += 1
                print(f"[{saved}/{COUNT}] {out.name}")

                if saved >= COUNT:
                    break

            cont = (data.get("continue") or {}).get("gcmcontinue")
            if not cont:
                break
            time.sleep(0.5)

    print(f"Listo. Guardadas {saved} imágenes en {OUT_DIR}")
    print("Revisa 'manifest.csv' para autor y licencia (útil para atribución).")

if __name__ == "__main__":
    main()
