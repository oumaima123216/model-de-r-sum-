from flask import Flask, request, render_template
#import requests
from extraction import traiter_pdf

from base import session, document_QHSE
import os
from google import genai

MODEL_ID = "gemini-2.5-flash"
client = genai.Client(api_key='AIzaSyDjv5E0s4SFZj8w39tl09KMM0lZjzL8Hn0')


app = Flask(__name__)

@app.route('/', methods=['GET', 'POST'])
def index():
    if request.method == "POST":
        fichier = request.files["pdf"]
        if fichier and( fichier.filename.endswith(".pdf")or fichier.filename.endswith(".PDF")):
            chemin_pdf = f"uploads/{fichier.filename}"
            fichier.save(chemin_pdf)

            print(f"📂 PDF enregistré : {chemin_pdf}")  # DEBUG

            # Extraction t
            # exte
            texte = traiter_pdf(chemin_pdf)
            print("le texte extrait")
            
            
            

            # Résumé
            response= client.models.generate_content(
            model=MODEL_ID,
                contents=f"faire un resume court de ce texte   :\n\n{texte}")
            

            resumecourt = response.text.strip()
            response= client.models.generate_content(
            model=MODEL_ID,
                contents=f"faire un resume moyen  de ce texte   :\n\n{texte}")
    
            resumemoy = response.text.strip()

            response= client.models.generate_content(
            model=MODEL_ID,
                contents=f"faire un resume long  de ce texte   :\n\n{texte}")
            resumelong = response.text.strip()
            import markdown


            resumecourt = markdown.markdown(resumecourt)
            resumemoy = markdown.markdown(resumemoy)
            resumelong = markdown.markdown(resumelong)


            


            print("Résumé court :")
            print("Résumé moyen :")
            print("Résumé long :")
            



            #if not resume.strip():
                #return "❌ Résumé vide. Vérifie ton extraction ou ton modèle IA."

            # Enregistrement BDD
            doc=document_QHSE(titre =fichier.filename ,texte_original=texte + "\n\n\n\n\n\n\n\n\n\n", resume_court=resumecourt + "\n\n\n\n\n\n\n\n\n\n", resume_moyen=resumemoy+"\n\n\n\n\n\n\n\n\n\n", resume_long=resumelong)
           

            session.add(doc)
            session.commit()
            return render_template("index.html", titre=fichier.filename, resumecourt=resumecourt, resumemoy=resumemoy, resumelong=resumelong)

    return render_template("index.html")

if __name__ == "__main__":
    app.run(debug=True)
