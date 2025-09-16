from pdfminer.high_level import extract_pages
from pdfminer.layout import LTTextContainer, LTChar
import re
import unicodedata

# (Garde toutes tes fonctions auxiliaires : est_titre_principal, nettoyer_texte, etc. ici)

def est_titre_principal(texte):
    if len(texte) > 2:
        lignes = texte.split()
        if len(lignes) <= 10:
            if re.match(r"^\d+(\.\d+)+\s+.+", texte):
                return False
            return re.search(r"\b(Introduction|Chapitre\s+\w+|Conclusion|Résumé|Analyse|Préface|Annexe)\b", texte, re.IGNORECASE) \
                or re.match(r"(?i)^([IVXLCDM]+)\.\s+", texte) \
                or re.match(r"^(\d+\.)+\s+.+|"
                            r"^(CHAPITRE\s+)?[IVXLCDM]+\b.|"
                            r"^[A-Z\s]{5,}$|"
                            r"^\d+\s+.+|"                # 👉 Pour "5 Leadership"
                            r"^(Chapitre|Partie|Section)\s+\w+|"
                            r"^[A-Z][a-z]+(?:\s+[a-z]+)+$", texte)
    return False   

def est_sous_titre(texte):
    return re.match(r"^\d+\.\d+\s+.+", texte)

def est_sous_sous_titre(texte):
    return re.match(r"^\d+\.\d+\.\d+\s+.+", texte) or re.match(r"^[IVXLCDM]+(\.\d+)+\s+.+", texte)

def est_contenu_principal(element, hauteur_page, marge_haut=50, marge_bas=55):
    y0 = element.y0
    y1 = element.y1
    return (y1 < hauteur_page - marge_haut) and (y0 > marge_bas)

def est_sous_sous__sous_titre(texte):
    # Accepte 3 niveaux ou plus (comme 1.2.3 ou 4.3.4.1 etc.)
    return re.match(r"^\d+(\.\d+){3}\s+.+", texte)

def nettoyer_texte(texte):
    texte = texte.replace("\x00", "")
    texte = texte.replace("NUL", "")
    
    # Remplacer <strong>…</strong> par **…**
    texte = re.sub(r"<\s*strong\s*>", "**", texte, flags=re.IGNORECASE)
    texte = re.sub(r"<\s*/\s*strong\s*>", "**", texte, flags=re.IGNORECASE)
    
    # Supprimer toutes les autres balises HTML
    texte = re.sub(r"<[^>]+>", "", texte)
    
    # Normalisation Unicode (enlève accents)
    texte = unicodedata.normalize('NFKD', texte).encode('ASCII', 'ignore').decode('utf-8')
    
    # Supprimer certains caractères indésirables
    texte = re.sub(r"[;:!%*#«»]", "", texte)
    
    # Espaces multiples → un seul
    texte = re.sub(r"\s+", " ", texte)
    
    # Mettre en minuscules
    texte = texte.lower()
    
    return texte.strip()

def texte_est_valide(texte):
    if re.search(r"\.indd", texte, re.IGNORECASE):
        return False
    if re.match(r"\d{2}/\d{2}/\d{4}", texte):
        return False
    if texte.strip().isdigit():
        return False
    return True

def get_police(ligne):
    try:
        for obj in ligne:
            if isinstance(obj, LTChar):
                return obj.fontname
    except Exception:
        return None    
    return None

def get_fontsize(ligne):
    try:
        for obj in ligne:
            if isinstance(obj, LTChar):
                return obj.size
        if isinstance(obj, LTChar):
            return obj.size
    except Exception:
        return None
    return None

def traiter_pdf(fichier_pdf):
    contenu = ""
    police1 = None
    fontsize1 = None
    import logging


    logging.getLogger("pdfminer").setLevel(logging.ERROR)

    

    for page_layout in extract_pages(fichier_pdf):
        hauteur_page = page_layout.bbox[3]
        for element in page_layout:
            if isinstance(element, LTTextContainer) and est_contenu_principal(element, hauteur_page):
                for ligne in element:
                    texte = ligne.get_text().strip()
                    if not texte or not texte_est_valide(texte):
                        continue

                    police2 = get_police(ligne)
                    fontsize2 = get_fontsize(ligne)

                    if est_sous_sous_titre(texte) and (police2 != police1 or fontsize2 != fontsize1):
                        texte_nettoye = nettoyer_texte(texte)
                        contenu += "\n---- SOUS-SOUS-TITRE ---- " + texte_nettoye + "\n"
                    elif est_sous_sous__sous_titre(texte) and (police2 != police1 or fontsize2 != fontsize1):
                        contenu += "\n---- SOUS-SOUS-SOUS-TITRE ---- " + nettoyer_texte(texte) + "\n"
                    elif est_sous_titre(texte) and (police2 != police1 or fontsize2 != fontsize1):
                        texte_nettoye = nettoyer_texte(texte)
                        contenu += "\n-- SOUS-TITRE -- " + texte_nettoye + "\n"
                    elif est_titre_principal(texte) and (police2 != police1 or fontsize2 != fontsize1):
                        texte_nettoye = nettoyer_texte(texte)
                        contenu += "\n-- TITRE PRINCIPAL ---- " + texte_nettoye + "  ---- TITRE PRINCIPAL\n"
                    else:
                        contenu += texte + "\n"

                    police1 = police2
                    fontsize1 = fontsize2

    return contenu