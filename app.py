import streamlit as st
import pandas as pd
import base64
from io import BytesIO
from PIL import Image
from datetime import date

# ==========================================
# CONFIGURATION DE LA PAGE
# ==========================================
st.set_page_config(page_title="PNEPS - Comité d'Experts", layout="wide", page_icon="👨‍🏫")

# ==========================================
# UTILISATEURS & RÔLES
# ==========================================
USERS = {
    "admin": {"password": "kader", "role": "admin"},
    "expert": {"password": "expert", "role": "expert"}
}

# ==========================================
# TRADUCTIONS ET DICTIONNAIRE
# ==========================================
T = {
    'fr': {
        'prog_title': "Programme National d'Éducation Sanitaire",
        'comite_title': "Comité d'Experts en Soutien aux Programmes",
        'tab_list': "📋 Tableau de bord (CRUD)",
        'tab_add': "➕ Ajouter un Expert",
        'tab_gallery': "🖼️ Galerie des Profils",
        'f_nom': "Nom complet",
        'f_date_n': "Date de naissance (JJ/MM/AAAA)",
        'f_lieu_n': "Lieu de naissance",
        'f_wa': "WhatsApp",
        'f_email': "Adresse électronique",
        'f_social': "Page réseaux sociaux (URL)",
        'f_diplome': "Diplômes",
        'f_domaine': "Domaine d'expertise",
        'f_fonctions': "Principales fonctions occupées",
        'f_exp': "Années d'expérience",
        'f_exp_com': "Exp. en communication et normes sociales",
        'f_photo': "Photo personnelle",
        'btn_save': "💾 Enregistrer l'Expert",
        'success_add': "✅ Expert ajouté avec succès !",
        'err_req': "⚠️ Veuillez remplir les champs obligatoires (Nom, WhatsApp, Domaine).",
        'crud_info': "💡 **GESTION DES EXPERTS :**",
        'crud_help': "• **Modifier :** Double-cliquez sur une cellule.<br>• **Supprimer :** Cochez la ligne (à gauche) puis cliquez sur la corbeille (en haut à droite).",
        'empty_gal': "La galerie est vide.",
        'empty_tab': "Aucun expert n'a été ajouté pour le moment.",
        'years': "ans",
        # Textes Auth
        'login_title': "🔒 Connexion au Système",
        'username': "Nom d'utilisateur",
        'password': "Mot de passe",
        'btn_login': "Se connecter",
        'err_login': "Identifiants incorrects !",
        'btn_logout': "Déconnexion",
        'expert_mode_msg': "🛡️ **Mode Expert :** Vous avez uniquement l'autorisation d'ajouter de nouveaux experts."
    },
    'ar': {
        'prog_title': "البرنامج الوطني للتثقيف الصحي",
        'comite_title': "لجنة خبراء دعم البرنامج",
        'tab_list': "📋 لوحة القيادة (إدارة البيانات)",
        'tab_add': "➕ إضافة خبير",
        'tab_gallery': "🖼️ معرض الملفات الشخصية",
        'f_nom': "الاسم الكامل",
        'f_date_n': "تاريخ الميلاد (يوم/شهر/سنة)",
        'f_lieu_n': "محل الميلاد",
        'f_wa': "الوتساب",
        'f_email': "البريد الالكتروني",
        'f_social': "الموقع علي التواصل الاجتماعي",
        'f_diplome': "المؤهل العلمي",
        'f_domaine': "المجال",
        'f_fonctions': "اهم الوظائف التي تقلدت",
        'f_exp': "عدد سنوات الخبرة",
        'f_exp_com': "التجربة في مجال التواصل وتغيير المسلكيات والنظم الاجتماعية",
        'f_photo': "صورة شخصية",
        'btn_save': "💾 حفظ بيانات الخبير",
        'success_add': "✅ تم إضافة الخبير بنجاح!",
        'err_req': "⚠️ يرجى ملء الحقول الإلزامية (الاسم، الوتساب، المجال).",
        'crud_info': "💡 **إدارة الخبراء :**",
        'crud_help': "• **تعديل:** انقر مرتين على أي خلية.<br>• **حذف:** ضع علامة في المربع يسار الصف، ثم انقر على أيقونة سلة المهملات في الأعلى.",
        'empty_gal': "المعرض فارغ.",
        'empty_tab': "لا يوجد خبراء مضافين حتى الآن.",
        'years': "سنة",
        # Textes Auth
        'login_title': "🔒 تسجيل الدخول إلى النظام",
        'username': "اسم المستخدم",
        'password': "كلمة المرور",
        'btn_login': "تسجيل الدخول",
        'err_login': "بيانات الاعتماد غير صحيحة!",
        'btn_logout': "تسجيل الخروج",
        'expert_mode_msg': "🛡️ **وضع الخبير:** لديك فقط صلاحية إضافة خبراء جدد."
    }
}

# ==========================================
# INITIALISATION DE L'ÉTAT
# ==========================================
if 'lang' not in st.session_state:
    st.session_state.lang = 'ar'
if 'logged_in' not in st.session_state:
    st.session_state.logged_in = False
if 'role' not in st.session_state:
    st.session_state.role = None
if 'username' not in st.session_state:
    st.session_state.username = None

if 'experts_df' not in st.session_state:
    df = pd.DataFrame(columns=[
        'Photo_B64', 'Nom', 'Date_Naissance', 'Lieu_Naissance', 
        'WhatsApp', 'Email', 'Reseaux_Sociaux', 'Diplomes', 
        'Domaine', 'Fonctions', 'Experience', 'Exp_Communication'
    ])
    df['Date_Naissance'] = pd.to_datetime(df['Date_Naissance'], errors='coerce')
    st.session_state.experts_df = df

def t(key):
    return T[st.session_state.lang].get(key, key)

def image_to_base64(image_upload):
    if image_upload is not None:
        image = Image.open(image_upload)
        image.thumbnail((150, 150))
        buffered = BytesIO()
        image.save(buffered, format="PNG")
        img_str = base64.b64encode(buffered.getvalue()).decode()
        return f"data:image/png;base64,{img_str}"
    return None

# ==========================================
# BARRE LATÉRALE ET CSS DYNAMIQUE
# ==========================================
with st.sidebar:
    st.markdown("<h1 style='text-align:center;'>🇲🇷</h1>", unsafe_allow_html=True)
    lang_choice = st.radio("🌐 Langue / لغة", ["عربي", "Français"], index=0 if st.session_state.lang == 'ar' else 1)
    st.session_state.lang = 'ar' if lang_choice == "عربي" else 'fr'
    
    st.divider()
    
    # Affichage des infos de l'utilisateur si connecté
    if st.session_state.logged_in:
        st.markdown(f"👤 **{st.session_state.username.upper()}** ({st.session_state.role})")
        if st.session_state.role == 'admin':
            st.markdown(f"📊 **Total Experts : {len(st.session_state.experts_df)}**")
        
        if st.button(f"🚪 {t('btn_logout')}", use_container_width=True):
            st.session_state.logged_in = False
            st.session_state.role = None
            st.session_state.username = None
            st.rerun()

direction = "rtl" if st.session_state.lang == 'ar' else "ltr"
align = "right" if st.session_state.lang == 'ar' else "left"
font_family = "'Cairo', sans-serif" if st.session_state.lang == 'ar' else "sans-serif"

st.markdown(f"""
<link href="https://fonts.googleapis.com/css2?family=Cairo:wght@400;600;800&display=swap" rel="stylesheet">
<style>
    .stApp {{ direction: {direction}; font-family: {font_family}; background-color: #f8fafc; }}
    p, h1, h2, h3, h4, h5, h6, span, label, div {{ font-family: {font_family} !important; }}
    .stTextInput label, .stNumberInput label, .stDateInput label, .stTextArea label, .stFileUploader label {{
        text-align: {align} !important; display: block !important; width: 100%;
    }}
    input, textarea {{ text-align: {align} !important; direction: {direction} !important; }}
    button[data-baseweb="tab"] {{ font-family: {font_family} !important; }}
    [data-testid="stDataFrame"] {{ direction: {direction} !important; }}
    
    .header-box {{ background: linear-gradient(135deg, #1e40af 0%, #3b82f6 100%); padding: 30px; border-radius: 12px; color: white; text-align: center; margin-bottom: 30px; box-shadow: 0 4px 6px rgba(0,0,0,0.1); }}
    .header-title {{ font-size: 2.2rem; font-weight: 800; margin: 0; color: white; }}
    .header-sub {{ font-size: 1.4rem; font-weight: 600; margin-top: 10px; color: #dbeafe; }}
    .expert-card {{ background: white; padding: 20px; border-radius: 10px; box-shadow: 0 2px 10px rgba(0,0,0,0.05); border: 1px solid #e2e8f0; text-align: center; margin-bottom: 20px; }}
    .expert-img {{ width: 120px; height: 120px; border-radius: 50%; object-fit: cover; border: 4px solid #3b82f6; margin-bottom: 15px; }}
    
    /* Login Box */
    .login-box {{ background: white; padding: 40px; border-radius: 15px; box-shadow: 0 10px 25px rgba(0,0,0,0.1); border-top: 5px solid #1e40af; margin-top: 50px; text-align: center; }}
</style>
""", unsafe_allow_html=True)


# ==========================================
# SYSTÈME D'AUTHENTIFICATION (LOGIN)
# ==========================================
if not st.session_state.logged_in:
    c1, c2, c3 = st.columns([1, 2, 1])
    with c2:
        st.markdown(f"<div class='login-box'>", unsafe_allow_html=True)
        st.markdown(f"<h1 style='color: #1e40af; font-size: 2rem; margin-bottom: 20px;'>{t('login_title')}</h1>", unsafe_allow_html=True)
        
        with st.form("login_form"):
            username = st.text_input(t('username'))
            password = st.text_input(t('password'), type="password")
            submitted = st.form_submit_button(t('btn_login'), use_container_width=True)
            
            if submitted:
                if username in USERS and USERS[username]['password'] == password:
                    st.session_state.logged_in = True
                    st.session_state.role = USERS[username]['role']
                    st.session_state.username = username
                    st.rerun()
                else:
                    st.error(t('err_login'))
        st.markdown("</div>", unsafe_allow_html=True)
    st.stop()  # Stoppe l'exécution ici si non connecté


# ==========================================
# APPLICATION PRINCIPALE (EN-TÊTE)
# ==========================================
st.markdown(f"""
<div class="header-box">
    <div style="font-size: 3rem; margin-bottom: 10px;">🇲🇷</div>
    <h1 class="header-title">{t('prog_title')}</h1>
    <h2 class="header-sub">{t('comite_title')}</h2>
</div>
""", unsafe_allow_html=True)


# ==========================================
# VUES SÉPARÉES SELON LE RÔLE
# ==========================================
def render_add_form():
    with st.form("form_add_expert", clear_on_submit=True):
        col1, col2 = st.columns(2)
        with col1:
            nom = st.text_input(f"{t('f_nom')} *")
            date_n = st.date_input(t('f_date_n'), min_value=date(1900, 1, 1), max_value=date(2030, 12, 31), value=None, format="DD/MM/YYYY")
            lieu_n = st.text_input(t('f_lieu_n'))
            wa = st.text_input(f"{t('f_wa')} *")
            email = st.text_input(t('f_email'))
            social = st.text_input(t('f_social'))
            
        with col2:
            diplome = st.text_input(t('f_diplome'))
            domaine = st.text_input(f"{t('f_domaine')} *")
            exp = st.number_input(t('f_exp'), min_value=0, max_value=60, value=0, step=1)
            photo_file = st.file_uploader(t('f_photo'), type=['jpg', 'jpeg', 'png'])
        
        fonctions = st.text_area(t('f_fonctions'))
        exp_com = st.text_area(t('f_exp_com'))
        
        submitted = st.form_submit_button(t('btn_save'))
        
        if submitted:
            if nom and wa and domaine:
                photo_b64 = image_to_base64(photo_file) if photo_file else None
                new_expert = pd.DataFrame([{
                    'Photo_B64': photo_b64, 'Nom': nom, 'Date_Naissance': pd.to_datetime(date_n) if date_n else pd.NaT,
                    'Lieu_Naissance': lieu_n, 'WhatsApp': wa, 'Email': email, 'Reseaux_Sociaux': social,
                    'Diplomes': diplome, 'Domaine': domaine, 'Fonctions': fonctions, 'Experience': exp, 'Exp_Communication': exp_com
                }])
                st.session_state.experts_df = pd.concat([st.session_state.experts_df, new_expert], ignore_index=True)
                st.success(t('success_add'))
            else:
                st.error(t('err_req'))


# -----------------------------------------------------
# RÔLE : EXPERT (Ajout Seulement)
# -----------------------------------------------------
if st.session_state.role == 'expert':
    st.info(t('expert_mode_msg'))
    st.markdown(f"### {t('tab_add')}")
    render_add_form()


# -----------------------------------------------------
# RÔLE : ADMIN (Contrôle Total)
# -----------------------------------------------------
elif st.session_state.role == 'admin':
    tab1, tab2, tab3 = st.tabs([t('tab_list'), t('tab_add'), t('tab_gallery')])
    
    # -- ONGLET 1 : CRUD --
    with tab1:
        st.markdown(f"### {t('tab_list')}")
        st.info(f"{t('crud_info')}<br>{t('crud_help')}", icon="ℹ️")
        
        if not st.session_state.experts_df.empty:
            column_config = {
                "Photo_B64": st.column_config.ImageColumn("Photo", help="Aperçu"),
                "WhatsApp": st.column_config.TextColumn(t('f_wa')),
                "Experience": st.column_config.NumberColumn(t('f_exp'), format="%d"),
                "Date_Naissance": st.column_config.DateColumn(t('f_date_n'), format="DD/MM/YYYY")
            }
            
            edited_df = st.data_editor(
                st.session_state.experts_df, column_config=column_config,
                use_container_width=True, num_rows="dynamic", key="expert_editor", height=500
            )
            st.session_state.experts_df = edited_df
            
            export_df = st.session_state.experts_df.drop(columns=['Photo_B64'])
            export_df['Date_Naissance'] = export_df['Date_Naissance'].dt.strftime('%d/%m/%Y')
            st.download_button(
                label="📥 Exporter vers Excel / تصدير إلى Excel",
                data=export_df.to_csv(index=False).encode('utf-8-sig'),
                file_name='comite_experts_pneps.csv', mime='text/csv'
            )
        else:
            st.warning(t('empty_tab'))
            
    # -- ONGLET 2 : AJOUT --
    with tab2:
        st.markdown(f"### {t('tab_add')}")
        render_add_form()

    # -- ONGLET 3 : GALERIE --
    with tab3:
        st.markdown(f"### {t('tab_gallery')}")
        if not st.session_state.experts_df.empty:
            cols = st.columns(3)
            for index, row in st.session_state.experts_df.iterrows():
                col = cols[index % 3]
                img_src = row['Photo_B64'] if pd.notna(row['Photo_B64']) and row['Photo_B64'] != "" else "https://cdn.pixabay.com/photo/2015/10/05/22/37/blank-profile-picture-973460_1280.png"
                
                with col:
                    st.markdown(f"""
                    <div class="expert-card">
                        <img src="{img_src}" class="expert-img">
                        <h3 style="margin: 0; color: #1e3a8a;">{row['Nom']}</h3>
                        <p style="color: #3b82f6; font-weight: bold; margin: 5px 0;">{row['Domaine']}</p>
                        <p style="color: #64748b; font-size: 0.9rem; margin: 0; direction: ltr;"><i class="fab fa-whatsapp"></i> {row['WhatsApp']}</p>
                        <hr style="margin: 10px 0; border-top: 1px solid #e2e8f0;">
                        <p style="font-size: 0.85rem; color: #475569;"><b>{t('f_diplome')} :</b> {row['Diplomes']}</p>
                        <p style="font-size: 0.85rem; color: #475569;"><b>{t('f_exp')} :</b> {row['Experience']} {t('years')}</p>
                    </div>
                    """, unsafe_allow_html=True)
        else:
            st.warning(t('empty_gal'))