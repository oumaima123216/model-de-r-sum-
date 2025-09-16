import requests
import json  # <-- N'oublie pas cet import !


def resume_texte_local(texte,max=1000):
    url = "http://localhost:11434/api/generate"
    payload = {
        "model": "mistral",
        "prompt": f"Résume ce texte en français de façon claire et concise : {texte}",
        "max_tokens": max
    }

    response = requests.post(url, json=payload, stream=True)
    response.raise_for_status()

    texte_genere = ""
    for line in response.iter_lines():
        if line:
            try:
                data = line.decode('utf-8')
                json_data = json.loads(data)
                texte_genere += json_data.get("response", "")
            except Exception as e:
                print("Erreur de parsing ligne:", e)
    return texte_genere.strip()