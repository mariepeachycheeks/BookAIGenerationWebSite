from flask import Blueprint, render_template, request, redirect, url_for
import json
import os
from datetime import datetime
from lm_studio_client import lm_client
from affinage import lm_filter  
from vecteurs import StyleVec

systeme_style = StyleVec()
# systeme_style.initial_style_vec() 

bp = Blueprint('/', __name__)

@bp.route('/', methods=['GET', 'POST'])
def home():
    if request.method == 'POST':
        prompt = request.form.get('prompt', '').strip()
        age = request.form.get('age', '').strip()
        lang = request.form.get('langue', '').strip()  # Note: 'langue' vient du formulaire
        pages = request.form.get('pages', '').strip()
        
        if prompt and age and lang and pages:
            if not systeme_style.style_vec:
                systeme_style.initial_style_vec()
            

            #style_payload = {"prompt": prompt}
           # detected_styles = lm_filter.build_prompt_filtered(style_payload)
            detected_styles = systeme_style.chercher_style(prompt)
            
            # saved_demande = save_demandes(prompt, age, lang, pages)
            
            
            

            #ai_response = f"STYLES DETECTED: {', '.join(map(str, detected_styles))}"
            ai_response = lm_client.generate_response(prompt, age, lang, pages)
            
            
            # save_response(saved_demande["id"], ai_response, detected_styles)
            
            # return redirect(url_for('show_demande', demande_id=saved_demande["id"]))
        
        # Si des champs sont manquants, on reste sur la page avec les valeurs
        return render_template('index.html', 
                             age=age, 
                             lang=lang, 
                             pages=pages, 
                             prompt=prompt)
    
    
    return render_template('index.html')