import streamlit as st
import re
from supabase import create_client
from datetime import date, datetime, timedelta
from uuid import uuid4
from urllib.parse import quote
import streamlit.components.v1 as components

st.set_page_config(page_title="EnvoyerSomething", page_icon="✈️", layout="wide")
SUPABASE_URL = st.secrets.get("SUPABASE_URL", "")
SUPABASE_KEY = st.secrets.get("SUPABASE_SECRET_KEY", st.secrets.get("SUPABASE_KEY", ""))
SUPABASE_PUBLISHABLE_KEY = st.secrets.get("SUPABASE_PUBLISHABLE_KEY", "")
VERIFICATION_BUCKET = "traveller-verification-private"
BUCKET = st.secrets.get("SUPABASE_BUCKET", "envoyersomething-parcel-photos")
SUPPORT = "27718726504"

if not SUPABASE_URL or not SUPABASE_KEY:
    st.error("Configure SUPABASE_URL and SUPABASE_SECRET_KEY in Streamlit secrets.")
    st.stop()
sb = create_client(SUPABASE_URL, SUPABASE_KEY)

COUNTRIES = {
    "GA": {"fr": "Gabon", "en": "Gabon", "flag": "🇬🇦", "currency": "XAF", "cities": ["Libreville", "Port-Gentil", "Franceville", "Other"]},
    "ZA": {"fr": "Afrique du Sud", "en": "South Africa", "flag": "🇿🇦", "currency": "ZAR", "cities": ["Johannesburg", "Cape Town", "Durban", "Pretoria", "Other"]},
    "FR": {"fr": "France", "en": "France", "flag": "🇫🇷", "currency": "EUR", "cities": ["Paris", "Lyon", "Marseille", "Bordeaux", "Toulouse", "Nice", "Other"]},
}
# Four independent active routes. Each arrow is a separate direction.
ACTIVE_ROUTES = [("FR", "GA"), ("GA", "FR"), ("GA", "ZA"), ("ZA", "GA")]

T = {
"FR": {
"home":"Accueil","sender":"Publier un colis","carrier":"Publier un voyage","professionals":"Professionnels du transport","admin":"Administration","find_carrier":"Trouver un voyageur","find_parcel":"Trouver un colis","how":"Comment ça marche","ads":"Publicité",
"hero":"Votre colis trouve son voyage.","sub":"Une plateforme qui met en relation les expéditeurs et les voyageurs entre le Gabon, la France et l’Afrique du Sud.",
"send":"J’ai un colis à envoyer","travel":"Je voyage et j’ai des kilos disponibles","name":"Nom complet","phone":"WhatsApp (avec indicatif pays)","weight":"Poids du colis (kg) — facultatif","recipient":"Nom du destinataire","recipient_phone":"WhatsApp du destinataire",
"origin":"Pays de départ","origin_city":"Ville de départ","destination":"Pays de destination","destination_city":"Ville de destination","dates":"Dates d’envoi souhaitées (jusqu’à 3)","description":"Description du contenu","photo":"Photo du colis (facultatif)","offer":"Votre proposition par kg (facultatif)","currency":"Devise",
"capacity":"Capacité maximale disponible (kg) — facultatif","travel_date":"Date du voyage","travel_time":"Heure de départ (facultatif)","rate":"Tarif souhaité par kg — facultatif","publish":"Publier mon annonce","consent":"J’accepte que mes coordonnées soient visibles aux utilisateurs intéressés.",
"required":"Veuillez compléter les champs obligatoires et accepter l’affichage de vos coordonnées.","success":"Votre annonce a été publiée.","search":"Rechercher les correspondances","parcel_kg":"Poids du colis recherché (kg)","min_capacity":"Capacité minimale recherchée (kg)","matches":"Correspondances disponibles","none":"Aucune correspondance active trouvée.","contact":"Contacter sur WhatsApp","available":"Capacité disponible","price":"Tarif par kg",
"ad_title":"Faites connaître votre entreprise","ad_sub":"Six espaces publicitaires sont disponibles sur EnvoyerSomething.","book":"Réserver un espace publicitaire","safety":"Sécurité : vérifiez l’identité de l’autre partie, le contenu du colis et les règles douanières avant tout accord. Les articles interdits ou réglementés ne doivent pas être transportés sans autorisation.",
"support":"Contacter le support","footer":"Développé par BILIWAKA MarketSpace","steps":["Publiez votre colis ou votre voyage.","Recherchez par trajet, poids et date.","Consultez les annonces et contactez l’autre partie sur WhatsApp.","Convenez ensemble du prix, de la remise et de la livraison."],
"from":"De","to":"À","select_dates":"Sélectionnez au moins une date future.","custom_city":"Précisez la ville","route_error":"Ce trajet n’est pas encore activé.","parcel":"Colis","traveller":"Voyageur","listing_currency":"Devise du pays de départ"
},
"EN": {
"home":"Home","sender":"List a parcel","carrier":"List a trip","professionals":"Professional transport","admin":"Admin","find_carrier":"Find a traveller","find_parcel":"Find a parcel","how":"How it works","ads":"Advertising",
"hero":"Every parcel finds its journey.","sub":"A platform connecting parcel senders and travellers between Gabon, France and South Africa.",
"send":"I have a parcel to send","travel":"I am travelling with spare kilos","name":"Full name","phone":"WhatsApp (include country code)","weight":"Parcel weight (kg) — optional","recipient":"Recipient full name","recipient_phone":"Recipient WhatsApp",
"origin":"Departure country","origin_city":"Departure city","destination":"Destination country","destination_city":"Destination city","dates":"Preferred sending dates (up to 3)","description":"Parcel contents description","photo":"Parcel photo (optional)","offer":"Your offer per kg (optional)","currency":"Currency",
"capacity":"Maximum available capacity (kg) — optional","travel_date":"Travel date","travel_time":"Departure time (optional)","rate":"Your requested rate per kg — optional","publish":"Publish my listing","consent":"I agree that my contact details may be visible to interested users.",
"required":"Complete the required fields and accept contact-detail visibility.","success":"Your listing has been published.","search":"Find matches","parcel_kg":"Parcel weight needed (kg)","min_capacity":"Minimum capacity needed (kg)","matches":"Available matches","none":"No active matches found.","contact":"Contact on WhatsApp","available":"Available capacity","price":"Rate per kg",
"ad_title":"Put your business in the spotlight","ad_sub":"Six advertising spaces are available on EnvoyerSomething.","book":"Book an advertising space","safety":"Safety: verify identity, parcel contents and customs requirements before any agreement. Do not carry prohibited or restricted items without the required authorisations.",
"support":"Contact support","footer":"Developed by BILIWAKA MarketSpace","steps":["Publish your parcel or your trip.","Search by route, weight and date.","Review listings and contact the other party on WhatsApp.","Agree together on price, handover and delivery."],
"from":"From","to":"To","select_dates":"Select at least one future date.","custom_city":"Specify the city","route_error":"This route is not active yet.","parcel":"Parcel","traveller":"Traveller","listing_currency":"Currency of departure country"
}}
if "lang" not in st.session_state:
    st.session_state.lang = "FR"
st.session_state.lang = st.selectbox("Langue / Language", ["FR", "EN"], index=0 if st.session_state.lang == "FR" else 1)
lang = st.session_state.lang
t = T[lang]

st.markdown("""
<style>
html,body,[class*="css"]{font-family:"DM Sans",sans-serif}
.block-container{max-width:1180px;padding:1rem 1.5rem 2.5rem}
[data-testid="stAppViewContainer"]{background:var(--background-color)!important;color:var(--text-color)!important}
[data-testid="stHeader"]{background:transparent!important}
.brand{font-weight:800;font-size:clamp(1.35rem,3vw,2rem);color:var(--text-color)!important;margin:2px 0 14px}
.brand span{color:#d89a12!important}
[data-testid="stImage"]{margin:2px 0 14px}
.hero{border-radius:22px;padding:42px 36px;color:#fff!important;background:linear-gradient(110deg,rgba(8,29,48,.94),rgba(16,54,78,.72)),url('https://images.unsplash.com/photo-1436491865332-7a61a109cc05?auto=format&fit=crop&w=1800&q=85') center/cover;margin:15px 0}
.hero h1{color:#fff!important;font-size:clamp(2rem,5vw,3.5rem);line-height:1.05}
.hero p{color:#edf4f8!important;max-width:720px}
.section{font-size:1.55rem;font-weight:800;color:var(--text-color)!important}
.ad{background:var(--secondary-background-color)!important;color:var(--text-color)!important;border:2px solid #89939e!important;border-radius:14px;padding:18px;text-align:center;min-height:105px;margin:0 0 14px;box-shadow:inset 0 0 0 1px rgba(127,140,155,.18),0 2px 8px rgba(0,0,0,.08)}
.ad b{color:var(--text-color)!important}
.ad p{color:var(--text-color)!important;opacity:.78}
div[data-testid="stForm"],div[data-testid="stVerticalBlockBorderWrapper"]{background:var(--secondary-background-color)!important;color:var(--text-color)!important;border:1px solid color-mix(in srgb,var(--text-color) 18%,transparent)!important;border-radius:16px!important}
div[data-testid="stForm"]{padding:18px!important}
[data-testid="stWidgetLabel"] p,[data-testid="stMarkdownContainer"] p,[data-testid="stMarkdownContainer"] li,[data-testid="stText"],[data-testid="stCaptionContainer"],label{color:var(--text-color)!important}
input,textarea,[data-baseweb="select"]>div,[data-baseweb="input"]>div{color:var(--text-color)!important;background:var(--secondary-background-color)!important}
.stButton>button,.stLinkButton>a{border-radius:10px!important;font-weight:700!important}
.nav-divider{height:38px;width:2px;background:#89939e;border-radius:2px;margin:2px auto 0;opacity:.9}
.stButton>button{border:1px solid #89939e!important;min-height:42px;border-radius:9px!important}
.stButton>button[kind="primary"]{border-color:#d89a12!important;box-shadow:inset 0 -2px 0 #d89a12}
.stButton>button[kind="primary"],.stLinkButton>a{background:#123b56!important;color:#fff!important;border:1px solid #123b56!important}
.stButton>button[kind="secondary"]{background:#dce5e9!important;color:#344b58!important;border:1px solid #aebdc5!important;box-shadow:inset 0 -2px 0 #c7d2d8!important}
.stButton>button[kind="secondary"]:hover{background:#cfdbe1!important;border-color:#91a6b1!important;color:#263f4c!important}
.stLinkButton>a{background:#dce5e9!important;color:#344b58!important;border:1px solid #aebdc5!important;box-shadow:inset 0 -2px 0 #c7d2d8!important}
.stLinkButton>a:hover{background:#cfdbe1!important;border-color:#91a6b1!important;color:#263f4c!important}
[data-testid="stSelectbox"]{overflow:visible!important;margin-bottom:8px}[data-testid="stSelectbox"] [data-baseweb="select"]{min-height:48px;height:48px;overflow:visible!important}
[data-testid="stSelectbox"] [data-baseweb="select"]>div{min-height:48px;height:48px;align-items:center;padding:2px 10px;box-sizing:border-box}
[data-testid="stSelectbox"] [data-baseweb="select"] input{color:var(--text-color)!important}
[data-testid="stSelectbox"] [data-baseweb="select"] svg{fill:var(--text-color)!important}
[data-testid="stAlert"]{border-radius:12px}
@media(max-width:640px){.block-container{padding-left:1rem;padding-right:1rem}.hero{padding:28px 20px}}
</style>
""", unsafe_allow_html=True)
st.image("assets/logo.webp", width=320)

def country_name(code):
    return COUNTRIES[code]["fr" if lang == "FR" else "en"]

def flag(code):
    return COUNTRIES[code]["flag"]

def currency_for(origin):
    return COUNTRIES[origin]["currency"]

def format_currency(code, amount):
    symbols = {"EUR":"€","XAF":"FCFA","ZAR":"R"}
    return f"{amount:,.2f} {symbols.get(code, code)}"

def wa(phone, message):
    return "https://wa.me/" + "".join(ch for ch in str(phone) if ch.isdigit()) + "?text=" + quote(message)


def choose_message_language(prefix):
    label = "Langue du message WhatsApp" if lang == "FR" else "WhatsApp message language"
    return st.selectbox(label, ["Français", "English"], key=prefix+"_message_language")

def contact_message(kind, message_language):
    messages = {
        "traveller": {
            "FR": "Bonjour, j'ai vu votre annonce sur EnvoyerSomething et souhaite discuter d'un colis.",
            "EN": "Hello, I saw your listing on EnvoyerSomething and would like to discuss sending a parcel."
        },
        "parcel": {
            "FR": "Bonjour, j'ai vu votre colis sur EnvoyerSomething et souhaite discuter du transport.",
            "EN": "Hello, I saw your parcel listing on EnvoyerSomething and would like to discuss its delivery."
        }
    }
    return messages[kind]["FR" if message_language == "Français" else "EN"]

def render_traveller_contact(listing):
    listing_id = str(listing["id"])
    session_ref = st.session_state.setdefault("contact_session_reference", str(uuid4()))

    # Read the moderation status before considering any saved acknowledgement.
    # A previously acknowledged sender must never bypass a later rejection.
    try:
        verification_response = (
            sb.table("envoyersomething_traveller_verifications")
            .select("status")
            .eq("traveller_listing_id", listing_id)
            .limit(1)
            .execute()
        )
        verification = verification_response.data[0] if verification_response.data else None
    except Exception as e:
        st.error(
            ("Impossible de vérifier le statut des documents. Le contact reste masqué. Détail : " if lang=="FR" else "Could not check document status. Contact remains hidden. Details: ")
            + str(e)
        )
        return

    verification_status = (verification or {}).get("status", "unverified")
    is_reviewed = verification_status == "reviewed"
    is_rejected = verification_status == "rejected"

    if is_reviewed:
        st.success("✓ Documents vérifiés par l’équipe EnvoyerSomething" if lang=="FR" else "✓ Documents reviewed by EnvoyerSomething")
        st.caption("La vérification des documents ne garantit ni l’identité absolue ni la bonne exécution du transport." if lang=="FR" else "Document review does not guarantee identity with certainty or successful delivery.")
    else:
        st.warning("⚠ Non vérifié — les documents n’ont pas encore été approuvés par notre équipe." if lang=="FR" else "⚠ Unverified — the documents have not yet been approved by our team.")

    if is_rejected:
        st.error("Les documents soumis ont été rejetés. Le contact reste indisponible." if lang=="FR" else "The submitted documents were rejected. Contact remains unavailable.")
        return

    acknowledged = False
    try:
        ack_response = (
            sb.table("envoyersomething_contact_acknowledgements")
            .select("id")
            .eq("traveller_listing_id", listing_id)
            .eq("session_reference", session_ref)
            .limit(1)
            .execute()
        )
        acknowledged = bool(ack_response.data)
    except Exception as e:
        st.error(
            ("Impossible de vérifier votre accord. Le contact reste masqué. Détail : " if lang=="FR" else "Could not verify your acknowledgement. Contact remains hidden. Details: ")
            + str(e)
        )
        return

    if acknowledged:
        # Keep the WhatsApp message language selector directly beside this
        # traveller's contact action, matching the support contact experience.
        message_language = choose_message_language("traveller_"+listing_id)
        st.link_button(t["contact"],wa(listing["phone"],contact_message("traveller",message_language)),key="traveller_contact_"+listing_id)
        return

    opened_key = "trust_info_open_"+listing_id
    if not st.session_state.get(opened_key,False):
        if st.button("Voir les informations de confiance et de sécurité" if lang=="FR" else "View trust and safety information",key="view_trust_"+listing_id,use_container_width=True):
            st.session_state[opened_key]=True
            st.rerun()
        return

    if is_reviewed:
        st.info("Les documents ont été examinés par l’équipe EnvoyerSomething. Cela ne constitue pas une garantie de livraison." if lang=="FR" else "The documents have been reviewed by EnvoyerSomething. This is not a guarantee of delivery.")
    elif verification_status == "submitted":
        st.warning("Documents reçus : seuls les contrôles automatiques de complétude ont été effectués. L’identité n’a pas été authentifiée et les documents n’ont pas encore été approuvés par un administrateur." if lang=="FR" else "Documents received: only automatic completeness checks have been performed. Identity has not been authenticated and the documents have not yet been approved by an administrator.")
    else:
        st.warning("Aucun dossier de vérification approuvé n’est disponible pour cette annonce. Faites preuve de prudence et vérifiez les informations avant tout paiement ou remise de colis." if lang=="FR" else "No approved verification record is available for this listing. Exercise caution and check details before paying or handing over a parcel.")

    st.warning(t["safety"])
    ack_key="trust_ack_checkbox_"+listing_id
    accepted=st.checkbox("J’ai lu ces informations et je comprends les précautions à prendre avant tout accord." if lang=="FR" else "I have read this information and understand the precautions to take before making an agreement.",key=ack_key)
    if st.button("J’accepte et souhaite afficher le contact" if lang=="FR" else "I acknowledge and want to reveal contact",key="ack_reveal_"+listing_id,use_container_width=True):
        if not accepted:
            st.error("Veuillez cocher la case de confirmation." if lang=="FR" else "Please tick the acknowledgement checkbox.")
        else:
            try:
                sb.table("envoyersomething_contact_acknowledgements").insert({
                    "traveller_listing_id":listing_id,
                    "session_reference":session_ref,
                    "acknowledgement_version":"2026-12-05-v1"
                }).execute()
                st.rerun()
            except Exception as e:
                st.error(("Votre accord n’a pas pu être enregistré. Le contact reste masqué. Détail : " if lang=="FR" else "Your acknowledgement could not be recorded. Contact remains hidden. Details: ") + str(e))

def active(table):
    return sb.table(table).select("*").eq("status","active").gte("expires_on",date.today().isoformat()).order("created_at",desc=True).execute().data or []

def allowed_admin_emails():
    raw = st.secrets.get("ADMIN_EMAILS", "")
    return {item.strip().lower() for item in raw.split(",") if item.strip()}

def current_admin():
    token = st.session_state.get("admin_access_token")
    email_allowlist = allowed_admin_emails()
    if not token or not SUPABASE_PUBLISHABLE_KEY or not email_allowlist:
        return None
    login_at = st.session_state.get("admin_login_at")
    if not login_at or (datetime.utcnow() - login_at).total_seconds() > 2700:
        for key in ("admin_access_token","admin_refresh_token","admin_user_id","admin_email","admin_login_at"):
            st.session_state.pop(key, None)
        return None
    try:
        auth_client = create_client(SUPABASE_URL, SUPABASE_PUBLISHABLE_KEY)
        user_response = auth_client.auth.get_user(token)
        user = getattr(user_response, "user", None)
        email = (getattr(user, "email", "") or "").lower()
        if email not in email_allowlist:
            return None
        st.session_state.admin_email = email
        st.session_state.admin_user_id = str(getattr(user, "id", "") or "")
        return user
    except Exception:
        for key in ("admin_access_token","admin_refresh_token","admin_user_id","admin_email","admin_login_at"):
            st.session_state.pop(key, None)
        return None

def upload_private_verification(path, data, mime):
    if mime not in ("image/jpeg","image/png","image/webp","application/pdf"):
        raise ValueError("Unsupported document format.")
    if not data or len(data) > 8 * 1024 * 1024:
        raise ValueError("Each verification file must be between 1 byte and 8 MB.")
    signatures = {
        "image/jpeg": data.startswith(b"\xff\xd8\xff"),
        "image/png": data.startswith(b"\x89PNG\r\n\x1a\n"),
        "image/webp": len(data) >= 12 and data[:4] == b"RIFF" and data[8:12] == b"WEBP",
        "application/pdf": data.startswith(b"%PDF-")
    }
    if not signatures.get(mime, False):
        raise ValueError("The file content does not match its declared format.")
    sb.storage.from_(VERIFICATION_BUCKET).upload(path, data, {"content-type":mime,"upsert":"false"})

def private_signed_url(path):
    result = sb.storage.from_(VERIFICATION_BUCKET).create_signed_url(path, 120)
    if isinstance(result, dict):
        return result.get("signedURL") or result.get("signedUrl")
    return getattr(result, "signed_url", None) or getattr(result, "signedURL", None)

def valid_phone(value):
    return len("".join(ch for ch in value if ch.isdigit())) >= 9

def optional_positive_number(label, key, placeholder="Optional"):
    raw = st.text_input(label, key=key, placeholder=placeholder)
    if not raw.strip():
        return None
    try:
        value = float(raw.replace(",", "."))
        if value <= 0:
            st.error("Enter a value greater than zero, or leave this field blank.")
            return -1
        return value
    except ValueError:
        st.error("Enter a valid number, or leave this field blank.")
        return -1

def reset_origin_cities(prefix):
    for code in COUNTRIES:
        for role in ("origin_city_", "destination_city_"):
            st.session_state.pop(prefix+role+code, None)
            st.session_state.pop(prefix+role+code+"_custom", None)

def reset_destination_cities(prefix):
    for code in COUNTRIES:
        st.session_state.pop(prefix+"destination_city_"+code, None)
        st.session_state.pop(prefix+"destination_city_"+code+"_custom", None)

def city_selector(country_code, label, key):
    cities = COUNTRIES[country_code]["cities"]
    city = st.selectbox(label, cities, key=key)
    if city == "Other":
        city = st.text_input(t["custom_city"], key=key+"_custom")
    return city

def select_route(prefix):
    c1,c2 = st.columns(2)
    with c1:
        available_origins = list(dict.fromkeys(route[0] for route in ACTIVE_ROUTES))
        origin = st.selectbox(t["origin"], available_origins, format_func=lambda x:f'{flag(x)} {country_name(x)}', key=prefix+"_origin", on_change=reset_origin_cities, args=(prefix,))
    with c2:
        available_destinations = [destination for route_origin, destination in ACTIVE_ROUTES if route_origin == origin]
        destination = st.selectbox(t["destination"], available_destinations, format_func=lambda x:f'{flag(x)} {country_name(x)}', key=prefix+"_destination_"+origin, on_change=reset_destination_cities, args=(prefix,))
    c3,c4 = st.columns(2)
    with c3: origin_city = city_selector(origin,t["origin_city"],prefix+"_origin_city_"+origin)
    with c4: destination_city = city_selector(destination,t["destination_city"],prefix+"_destination_city_"+destination)
    return origin,destination,origin_city,destination_city

def route_active(origin,destination):
    return (origin,destination) in ACTIVE_ROUTES

def cleanup():
    try:
        today = date.today().isoformat()
        sb.table("envoyersomething_parcels").delete().lt("expires_on",today).execute()
        # Keep expired traveller rows while their private verification records may
        # still be within the 30-day retention period. Scheduled secure deletion
        # will be added in the later retention phase.
    except Exception:
        pass
cleanup()

keys = ["home","sender","carrier","professionals","how","ads","admin"]
if "page" not in st.session_state:
    st.session_state.page = "home"

if "page_history" not in st.session_state:
    st.session_state.page_history = []

def navigate_to(target):
    current = st.session_state.page
    if target != current:
        st.session_state.page_history.append(current)
        st.session_state.page = target

def go_back():
    if st.session_state.page_history:
        st.session_state.page = st.session_state.page_history.pop()
    else:
        st.session_state.page = "home"
nav_layout = []
for i in range(len(keys)):
    nav_layout.append(1)
    if i < len(keys)-1:
        nav_layout.append(0.035)
nav = st.columns(nav_layout)
for i,key in enumerate(keys):
    with nav[i*2]:
        if st.button(t[key],key="nav_"+key,use_container_width=True,type="primary" if st.session_state.page==key else "secondary"):
            navigate_to(key)
            st.rerun()
    if i < len(keys)-1:
        with nav[i*2+1]:
            st.markdown('<div class="nav-divider"></div>',unsafe_allow_html=True)
page = st.session_state.page

if page == "home":

    st.markdown("### 🔎 Recherches rapides · 7 prochains jours" if lang == "FR" else "### 🔎 Quick searches · next 7 days")
    weekly_a,weekly_b=st.columns(2)
    with weekly_a:
        if st.button("📦 Colis à envoyer cette semaine" if lang == "FR" else "📦 Parcels to Send This Week",key="home_weekly_parcels",use_container_width=True,type="primary"):
            navigate_to("weekly_parcels")
            st.rerun()
    with weekly_b:
        if st.button("✈️ Voyageurs avec kilos disponibles cette semaine" if lang == "FR" else "✈️ Travellers with Available Kilos This Week",key="home_weekly_travellers",use_container_width=True):
            navigate_to("weekly_travellers")
            st.rerun()

    if st.button("🚚 Professionnels du transport · Expédition professionnelle & Groupage" if lang == "FR" else "🚚 Professional transport · Professional shipping & Groupage",key="home_professionals",use_container_width=True):
        navigate_to("professionals")
        st.rerun()

    st.markdown("---")
    specific_a,specific_b=st.columns(2)
    with specific_a:
        st.markdown("**Vous recherchez un voyage précis ?**" if lang == "FR" else "**Looking for a specific trip?**")
        if st.button("✈️ Trouver un voyageur" if lang == "FR" else "✈️ Find a traveller",key="home_find_carrier",use_container_width=True):
            navigate_to("find_carrier")
            st.rerun()
    with specific_b:
        st.markdown("**Vous recherchez un colis précis ?**" if lang == "FR" else "**Looking for a specific parcel?**")
        if st.button("📦 Trouver un colis" if lang == "FR" else "📦 Find a parcel",key="home_find_parcel",use_container_width=True):
            navigate_to("find_parcel")
            st.rerun()

    st.markdown(f'<div class="hero"><small style="color:#f2c66d;font-weight:800;letter-spacing:2px">🇬🇦 GABON ⇄ 🇫🇷 FRANCE &nbsp; | &nbsp; 🇬🇦 GABON ⇄ 🇿🇦 SOUTH AFRICA</small><h1>{t["hero"]}</h1><p>{t["sub"]}</p></div>',unsafe_allow_html=True)
    a,b=st.columns(2)
    with a:
        if st.button("📦 "+t["send"],use_container_width=True,type="primary"):navigate_to("sender");st.rerun()
    with b:
        if st.button("✈️ "+t["travel"],use_container_width=True):navigate_to("carrier");st.rerun()
    components.html("""<div style="height:145px;overflow:hidden;border-radius:16px;color:white"><div style="display:flex;width:300%;height:100%;animation:slide 15s infinite"><div style="width:33.333%;padding:24px;background:linear-gradient(110deg,#102a43,#1d5873);box-sizing:border-box"><b style="color:#f2c66d">🇬🇦 GABON ⇄ 🇿🇦 AFRIQUE DU SUD</b><h2 style="color:white">Envoyez vos colis au Gabon</h2><p>Trouvez des voyageurs au départ de l’Afrique du Sud.</p></div><div style="width:33.333%;padding:24px;background:linear-gradient(110deg,#183b56,#946c2d);box-sizing:border-box"><b style="color:#ffe0a0">🇬🇦 GABON ⇄ 🇫🇷 FRANCE</b><h2 style="color:white">France et Gabon, plus proches</h2><p>Publiez un colis ou proposez vos kilos disponibles.</p></div><div style="width:33.333%;padding:24px;background:linear-gradient(110deg,#102a43,#315c52);box-sizing:border-box"><b style="color:#f2c66d">SIX ESPACES PUBLICITAIRES</b><h2 style="color:white">Réservez votre visibilité</h2><p>Promouvez votre entreprise sur EnvoyerSomething.</p></div></div></div><style>@keyframes slide{0%,28%{transform:translateX(0)}33%,61%{transform:translateX(-33.333%)}66%,94%{transform:translateX(-66.666%)}100%{transform:translateX(0)}}</style>""",height=155)
    st.markdown(f'<div class="section">{t["ad_title"]}</div><p>{t["ad_sub"]}</p>',unsafe_allow_html=True)
    cols=st.columns(3)
    for i in range(1,7):
        with cols[(i-1)%3]:
            st.markdown(f'<div class="ad"><b>ESPACE PUBLICITAIRE {i:02d}</b><p style="color:#718096">Votre annonce ici</p></div>',unsafe_allow_html=True)
    st.warning(t["safety"])

elif page == "weekly_parcels":
    title = "Colis à envoyer dans les 7 prochains jours" if lang == "FR" else "Parcels to Send Within the Next 7 Days"
    st.markdown(f'<div class="section">📦 {title}</div>',unsafe_allow_html=True)
    start=date.today()
    end=date.fromordinal(start.toordinal()+6)
    st.caption(("Période : du " if lang == "FR" else "Date range: ")+start.strftime("%d/%m/%Y")+" – "+end.strftime("%d/%m/%Y"))
    origin,destination,_,_=select_route("weekly_parcels")
    message_language = choose_message_language("weekly_parcels")
    go=st.button("Rechercher les colis" if lang == "FR" else "Search parcels",key="weekly_parcels_go",type="primary",use_container_width=True)
    if go:
        rows=[]
        for r in active("envoyersomething_parcels"):
            if r.get("origin_country")!=origin or r.get("destination_country")!=destination:
                continue
            try:
                matching_dates=sorted(d for d in (r.get("preferred_dates") or []) if start<=date.fromisoformat(str(d)[:10])<=end)
            except (TypeError,ValueError):
                matching_dates=[]
            if matching_dates:
                r["_weekly_dates"]=matching_dates
                rows.append(r)
        st.markdown(f'### {t["matches"]} ({len(rows)})')
        if not rows:
            st.info(t["none"])
        for r in rows:
            with st.container(border=True):
                st.subheader("📦 "+str(r.get("name") or ""))
                st.write(f'{flag(origin)} {r.get("origin_city","")} → {flag(destination)} {r.get("destination_city","")}')
                st.write(("Dates disponibles : " if lang=="FR" else "Available dates: ")+", ".join(r["_weekly_dates"]))
                st.write(t["weight"]+": "+(str(r.get("weight_kg"))+" kg" if r.get("weight_kg") is not None else ("Non précisé" if lang=="FR" else "Not specified")))
                if r.get("description"): st.write(t["description"]+": "+str(r["description"]))
                if r.get("photo_url"): st.image(r["photo_url"],width=220)
                if r.get("offer_per_kg") is not None: st.write(t["offer"]+": "+format_currency(r["currency"],float(r["offer_per_kg"]))+"/kg")
                st.link_button(t["contact"],wa(r["phone"],contact_message("parcel",message_language)),key="weekly_parcel_contact_"+str(r.get("id")))

elif page == "weekly_travellers":
    title = "Voyageurs avec kilos disponibles dans les 7 prochains jours" if lang == "FR" else "Travellers With Available Kilos Within the Next 7 Days"
    st.markdown(f'<div class="section">✈️ {title}</div>',unsafe_allow_html=True)
    start=date.today()
    end=date.fromordinal(start.toordinal()+6)
    st.caption(("Période : du " if lang=="FR" else "Date range: ")+start.strftime("%d/%m/%Y")+" – "+end.strftime("%d/%m/%Y"))
    origin,destination,_,_=select_route("weekly_travellers")
    go=st.button("Rechercher les voyageurs" if lang=="FR" else "Search travellers",key="weekly_travellers_go",type="primary",use_container_width=True)
    if go:
        rows=[]
        for r in active("envoyersomething_travellers"):
            if r.get("origin_country")!=origin or r.get("destination_country")!=destination: continue
            try: travel_day=date.fromisoformat(str(r.get("travel_date"))[:10])
            except (TypeError,ValueError): continue
            if start<=travel_day<=end: rows.append(r)
        st.markdown(f'### {t["matches"]} ({len(rows)})')
        if not rows: st.info(t["none"])
        for r in rows:
            with st.container(border=True):
                st.subheader("✈️ "+str(r.get("name") or ""))
                st.write(f'{flag(origin)} {r.get("origin_city","")} → {flag(destination)} {r.get("destination_city","")}')
                st.write(("Date du voyage : " if lang=="FR" else "Travel date: ")+str(r.get("travel_date",""))+" "+str(r.get("travel_time") or ""))
                st.write(t["available"]+": "+(str(r.get("capacity_kg"))+" kg" if r.get("capacity_kg") is not None else ("Non précisée" if lang=="FR" else "Not specified")))
                st.write(t["price"]+": "+(format_currency(r["currency"],float(r["rate_per_kg"]))+"/kg" if r.get("rate_per_kg") is not None else ("À convenir" if lang=="FR" else "Contact traveller")))
                render_traveller_contact(r)

elif page == "professionals":
    st.markdown("## 🚚 Professionnels du transport" if lang == "FR" else "## 🚚 Professional transport companies")
    st.markdown("### Expédition professionnelle & Groupage" if lang == "FR" else "### Professional shipping & Groupage")
    st.write("Regroupez les colis de plusieurs clients pour réduire les frais d’expédition." if lang == "FR" else "Combine parcels from several customers to reduce shipping costs.")
    st.caption("Les entreprises peuvent publier leurs services de groupage sur les quatre trajets actifs. Les annonces restent en attente d’approbation avant leur publication." if lang == "FR" else "Companies can publish groupage services on the four active routes. Listings remain pending approval before publication.")
    tab_list, tab_search = st.tabs(["Publier une offre" if lang == "FR" else "Publish an offer", "Trouver un transporteur" if lang == "FR" else "Find a logistics company"])
    with tab_list:
        p_origin,p_destination,p_origin_city,p_destination_city = select_route("professional_groupage")
        with st.form("professional_groupage_form"):
            company = st.text_input("Nom de l’entreprise" if lang == "FR" else "Company name")
            contact_person = st.text_input("Personne responsable" if lang == "FR" else "Person in charge")
            company_phone = st.text_input("Téléphone / WhatsApp direct" if lang == "FR" else "Direct phone / WhatsApp", placeholder="+241... / +33... / +27...")
            company_email = st.text_input("Adresse e-mail de l’entreprise (obligatoire)" if lang == "FR" else "Company email address (required)", placeholder="company@gmail.com")
            service_type = st.selectbox("Mode de transport" if lang == "FR" else "Transport mode", ["Aérien","Routier","Maritime","Multimodal","Autre"] if lang == "FR" else ["Air freight","Road freight","Sea freight","Multimodal","Other"])
            p_currency = currency_for(p_origin)
            p_price = st.number_input(("Tarif indicatif par kg ("+p_currency+")" if lang == "FR" else "Indicative price per kg ("+p_currency+")"), min_value=0.0, step=0.5)
            p_min_kg = st.number_input("Poids minimum facturable (kg)" if lang == "FR" else "Minimum chargeable weight (kg)", min_value=0.0, step=0.5)
            p_capacity = st.number_input("Capacité disponible par départ (kg)" if lang == "FR" else "Available capacity per dispatch (kg)", min_value=0.0, step=5.0)
            p_frequency = st.number_input("Nombre de départs par semaine" if lang == "FR" else "Departures per week", min_value=1, max_value=7, value=1, step=1)
            p_days = st.multiselect("Jours habituels de départ" if lang == "FR" else "Usual dispatch days", ["Lundi","Mardi","Mercredi","Jeudi","Vendredi","Samedi","Dimanche"] if lang == "FR" else ["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"])
            p_next = st.date_input("Prochain départ (facultatif)" if lang == "FR" else "Next dispatch (optional)", value=None)
            p_transit = st.text_input("Délai de livraison estimé" if lang == "FR" else "Estimated transit time", placeholder="Ex. 5 à 8 jours / e.g. 5–8 days")
            p_delivery = st.selectbox("Service de collecte / livraison" if lang == "FR" else "Collection / delivery service", ["Dépôt en agence","Retrait à l’entrepôt","Porte-à-porte","Selon accord"] if lang == "FR" else ["Agency drop-off","Warehouse collection","Door-to-door","By arrangement"])
            p_description = st.text_area("Détails, conditions et restrictions" if lang == "FR" else "Details, terms and restrictions")
            p_consent = st.checkbox("J’autorise EnvoyerSomething à afficher les coordonnées professionnelles fournies." if lang == "FR" else "I authorise EnvoyerSomething to display the business contact details supplied.")
            p_submit = st.form_submit_button("Soumettre l’entreprise pour approbation" if lang == "FR" else "Submit company for approval", use_container_width=True)
        if p_submit:
            if not all([company.strip(), contact_person.strip(), valid_phone(company_phone), company_email.strip(), p_origin_city.strip(), p_destination_city.strip(), p_consent, p_days]) or not re.fullmatch(r"[^@\\s]+@[^@\\s]+\\.[^@\\s]+", company_email.strip()) or p_price <= 0 or p_capacity <= 0:
                st.error("Veuillez fournir une adresse e-mail valide, remplir les champs obligatoires, indiquer un tarif et une capacité, puis choisir les jours de départ." if lang == "FR" else "Enter a valid email address, complete the required fields, enter a price and capacity, and select dispatch days.")
            elif not route_active(p_origin,p_destination):
                st.error(t["route_error"])
            else:
                try:
                    payload = {
                        "company_name": company.strip(), "contact_person": contact_person.strip(),
                        "contact_phone": company_phone.strip(), "contact_email": company_email.strip().lower(),
                        "origin_country": p_origin, "destination_country": p_destination,
                        "origin_city": p_origin_city.strip(), "destination_city": p_destination_city.strip(),
                        "transport_mode": service_type, "price_per_kg": p_price, "currency": p_currency,
                        "minimum_chargeable_kg": p_min_kg or None, "available_capacity_kg": p_capacity,
                        "departures_per_week": p_frequency, "dispatch_days": p_days,
                        "next_dispatch_date": p_next.isoformat() if p_next else None,
                        "estimated_transit_time": p_transit.strip() or None, "delivery_service": p_delivery,
                        "description": p_description.strip() or None, "status": "pending"
                    }
                    sb.table("envoyersomething_professional_groupage").insert(payload).execute()
                    st.success("Votre entreprise a été soumise. L’annonce sera visible après approbation par EnvoyerSomething." if lang == "FR" else "Your company has been submitted. The listing will become visible after EnvoyerSomething approval.")
                except Exception as e:
                    st.error(("Impossible d’enregistrer l’offre. Vérifiez que la migration de la base de test a été appliquée. Détail : " if lang == "FR" else "Could not save the offer. Check that the test database migration has been applied. Details: ")+str(e))
    with tab_search:
        p_origin,p_destination,_,_ = select_route("professional_search")
        p_mode = st.selectbox("Mode de transport" if lang == "FR" else "Transport mode", ["Tous","Aérien","Routier","Maritime","Multimodal","Autre"] if lang == "FR" else ["All","Air freight","Road freight","Sea freight","Multimodal","Other"])
        if st.button("Rechercher les professionnels" if lang == "FR" else "Search logistics companies", key="professional_search_go", type="primary", use_container_width=True):
            try:
                query = sb.table("envoyersomething_professional_groupage").select("*").eq("status","approved").eq("origin_country",p_origin).eq("destination_country",p_destination).order("created_at",desc=True)
                if p_mode not in (["Tous"] if lang == "FR" else ["All"]):
                    query = query.eq("transport_mode",p_mode)
                offers = query.execute().data or []
                st.markdown(("### Offres approuvées (" if lang == "FR" else "### Approved offers (")+str(len(offers))+")")
                if not offers:
                    st.info("Aucune offre professionnelle approuvée pour ce trajet." if lang == "FR" else "No approved professional offers for this route yet.")
                for offer in offers:
                    with st.container(border=True):
                        st.subheader("🚚 "+str(offer.get("company_name","")))
                        st.write(f'{flag(p_origin)} {offer.get("origin_city","")} → {flag(p_destination)} {offer.get("destination_city","")}')
                        st.write(("Mode : " if lang == "FR" else "Mode: ")+str(offer.get("transport_mode","")))
                        st.write(("Tarif indicatif : " if lang == "FR" else "Indicative price: ")+format_currency(offer.get("currency",p_currency),float(offer.get("price_per_kg") or 0))+"/kg")
                        st.write(("Capacité par départ : " if lang == "FR" else "Capacity per dispatch: ")+str(offer.get("available_capacity_kg","—"))+" kg")
                        st.write(("Départs : " if lang == "FR" else "Departures: ")+str(offer.get("departures_per_week","—"))+(" fois/semaine" if lang == "FR" else " times/week"))
                        st.write(("Jours : " if lang == "FR" else "Days: ")+", ".join(offer.get("dispatch_days") or []))
                        if offer.get("next_dispatch_date"): st.write(("Prochain départ : " if lang == "FR" else "Next dispatch: ")+str(offer["next_dispatch_date"]))
                        if offer.get("estimated_transit_time"): st.write(("Délai estimé : " if lang == "FR" else "Estimated transit: ")+str(offer["estimated_transit_time"]))
                        if offer.get("delivery_service"): st.write(("Livraison : " if lang == "FR" else "Delivery: ")+str(offer["delivery_service"]))
                        if offer.get("description"): st.write(offer["description"])
                        if offer.get("contact_person"): st.caption(("Contact : " if lang == "FR" else "Contact: ")+str(offer["contact_person"]))
                        st.link_button("Contacter le responsable sur WhatsApp" if lang == "FR" else "Contact the person in charge on WhatsApp", wa(offer["contact_phone"], "Bonjour, j’ai trouvé votre offre de groupage sur EnvoyerSomething." if lang == "FR" else "Hello, I found your groupage offer on EnvoyerSomething."))
            except Exception as e:
                st.error(("Le module professionnel nécessite la migration de la base de test. " if lang == "FR" else "The professional module requires the test database migration. ")+str(e))

elif page == "admin":
    st.markdown("## 🔐 Administration sécurisée" if lang == "FR" else "## 🔐 Secure administration")
    admin_user = current_admin()
    if admin_user is None:
        if not SUPABASE_PUBLISHABLE_KEY:
            st.error("Ajoutez SUPABASE_PUBLISHABLE_KEY aux secrets Streamlit." if lang == "FR" else "Add SUPABASE_PUBLISHABLE_KEY to Streamlit secrets.")
        elif not allowed_admin_emails():
            st.error("Ajoutez les adresses autorisées dans ADMIN_EMAILS (séparées par des virgules)." if lang == "FR" else "Add authorised email addresses to ADMIN_EMAILS (comma-separated).")
        else:
            with st.form("admin_login_form"):
                admin_email_input=st.text_input("Adresse e-mail administrateur" if lang == "FR" else "Administrator email")
                admin_password_input=st.text_input("Mot de passe" if lang == "FR" else "Password",type="password")
                login=st.form_submit_button("Se connecter" if lang == "FR" else "Sign in",use_container_width=True)
            if login:
                if admin_email_input.strip().lower() not in allowed_admin_emails():
                    st.error("Cette adresse e-mail n’est pas autorisée." if lang == "FR" else "This email address is not authorised.")
                else:
                    try:
                        auth_client=create_client(SUPABASE_URL,SUPABASE_PUBLISHABLE_KEY)
                        auth_result=auth_client.auth.sign_in_with_password({"email":admin_email_input.strip(),"password":admin_password_input})
                        session=auth_result.session
                        if not session:
                            raise ValueError("Authentication did not return a session.")
                        st.session_state.admin_access_token=session.access_token
                        st.session_state.admin_refresh_token=session.refresh_token
                        st.session_state.admin_login_at=datetime.utcnow()
                        admin_user=current_admin()
                        if admin_user is None:
                            raise ValueError("This account is not authorised for administration.")
                        st.rerun()
                    except Exception:
                        for key in ("admin_access_token","admin_refresh_token","admin_user_id","admin_email","admin_login_at"):
                            st.session_state.pop(key,None)
                        st.error("Connexion refusée. Vérifiez le compte Auth et les identifiants." if lang == "FR" else "Sign-in failed. Check the Auth account and credentials.")
    else:
        top_a,top_b=st.columns([4,1])
        with top_a:
            st.success(("Connecté : "+str(st.session_state.get("admin_email",""))+" · session privée de 45 minutes") if lang=="FR" else ("Signed in: "+str(st.session_state.get("admin_email",""))+" · private 45-minute session"))
        with top_b:
            if st.button("Déconnexion" if lang=="FR" else "Log out",key="admin_logout"):
                for key in ("admin_access_token","admin_refresh_token","admin_user_id","admin_email","admin_login_at"):
                    st.session_state.pop(key,None)
                st.rerun()
        st.caption("L’accès est authentifié par Supabase Auth et limité aux e-mails autorisés dans les secrets du serveur. Chaque navigateur possède sa propre session." if lang=="FR" else "Access is authenticated by Supabase Auth and limited to emails authorised in server secrets.")

        # Test-only retention simulator. It creates clearly labelled, inactive
        # dummy records and invokes the same Edge Function in isolated test mode.
        st.markdown("### 🧪 Test de conservation automatique" if lang=="FR" else "### 🧪 Automatic retention test")
        st.warning("TEST UNIQUEMENT : crée deux voyageurs fictifs expirés. Le test ne modifie ni ne supprime les vrais voyageurs et ne touche aucun fichier du stockage." if lang=="FR" else "TEST ONLY: creates two expired fictional travellers. The test does not modify or delete real travellers and never touches stored files.")
        try:
            test_rows = sb.table("envoyersomething_traveller_verifications").select("id,dispute_hold,retention_until,traveller_listing_id").eq("retention_test_record",True).execute().data or []
            open_test_rows = len(test_rows)
            st.caption(("Dossiers fictifs encore présents : " if lang=="FR" else "Dummy test records still present: ")+str(open_test_rows))
            create_col, run_col = st.columns(2)
            with create_col:
                if st.button("Créer les deux dossiers fictifs" if lang=="FR" else "Create two dummy records",key="create_retention_test_fixtures",disabled=open_test_rows>0,use_container_width=True):
                    created_listing_ids = []
                    try:
                        past_day = (date.today()-timedelta(days=31)).isoformat()
                        expired_on = (date.today()-timedelta(days=1)).isoformat()
                        for suffix, hold in [("AUTO-DELETE",False),("DISPUTE-HOLD",True)]:
                            listing_payload = {
                                "name":"[TEST ONLY] EnvoyerSomething "+suffix,
                                "phone":"+00000000000",
                                "capacity_kg":10,
                                "destination":"Libreville",
                                "travel_date":past_day,
                                "travel_time":"12:00:00",
                                "rate_per_kg":None,
                                "currency":"ZAR",
                                "status":"inactive",
                                "expires_on":expired_on,
                                "origin_country":"ZA",
                                "origin_city":"Johannesburg",
                                "destination_country":"GA",
                                "destination_city":"Libreville"
                            }
                            listing_result = sb.table("envoyersomething_travellers").insert(listing_payload).execute()
                            listing_id = listing_result.data[0]["id"]
                            created_listing_ids.append(listing_id)
                            verification_payload = {
                                "traveller_listing_id":listing_id,
                                "document_type":"passport",
                                "document_object_path":"__retention_test__/no-real-document-"+suffix.lower()+".jpg",
                                "document_mime_type":"image/jpeg",
                                "document_size_bytes":1,
                                "profile_photo_object_path":"__retention_test__/no-real-photo-"+suffix.lower()+".jpg",
                                "profile_photo_mime_type":"image/jpeg",
                                "profile_photo_size_bytes":1,
                                "next_of_kin_name":"TEST ONLY — NOT A REAL PERSON",
                                "next_of_kin_phone":"+00000000000",
                                "status":"submitted",
                                "automatic_checks":{"test_fixture":True,"no_real_files":True},
                                "consent_at":datetime.utcnow().isoformat(),
                                "retention_until":expired_on,
                                "dispute_hold":hold,
                                "dispute_opened_at":datetime.utcnow().isoformat() if hold else None,
                                "dispute_note":"TEST ONLY — dispute hold simulation" if hold else None,
                                "retention_test_record":True
                            }
                            sb.table("envoyersomething_traveller_verifications").insert(verification_payload).execute()
                        sb.table("envoyersomething_admin_audit").insert({"action":"retention_test_fixtures_created","entity":"traveller_retention_test","record_id":"test-batch","details":{"count":2,"created_listing_ids":created_listing_ids}}).execute()
                        st.success("Deux dossiers fictifs expirés créés : un sans litige et un avec litige." if lang=="FR" else "Two expired dummy records created: one without a dispute and one protected by a dispute hold.")
                        st.rerun()
                    except Exception as test_error:
                        for listing_id in created_listing_ids:
                            try: sb.table("envoyersomething_travellers").delete().eq("id",listing_id).execute()
                            except Exception: pass
                        st.error(("Création des dossiers de test impossible : " if lang=="FR" else "Could not create test fixtures: ")+str(test_error))
            with run_col:
                if st.button("Exécuter le nettoyage de test" if lang=="FR" else "Run isolated retention test",key="run_retention_test",disabled=open_test_rows==0,use_container_width=True):
                    try:
                        test_result = sb.functions.invoke("expire-traveller-personal-data",invoke_options={"body":{"test_mode":True},"headers":{"Authorization":"Bearer "+st.session_state.admin_access_token,"apikey":SUPABASE_PUBLISHABLE_KEY}})
                        test_data = getattr(test_result,"data",test_result)
                        st.session_state["retention_test_last_result"] = test_data
                        sb.table("envoyersomething_admin_audit").insert({"action":"retention_test_run","entity":"traveller_retention_test","record_id":"test-run","details":test_data if isinstance(test_data,dict) else {"result":str(test_data)}}).execute()
                        st.success(("Résultat du test : " if lang=="FR" else "Test result: ")+str(test_data))
                        st.rerun()
                    except Exception as test_error:
                        st.error(("Échec du test de conservation : " if lang=="FR" else "Retention test failed: ")+str(test_error))
            if st.session_state.get("retention_test_last_result"):
                st.json(st.session_state["retention_test_last_result"])
        except Exception as test_setup_error:
            st.error(("Le module de test nécessite la migration de conservation dans la base Database : " if lang=="FR" else "The test module requires the retention migration in the Database project: ")+str(test_setup_error))
        st.markdown("### Vérifications des voyageurs" if lang=="FR" else "### Traveller verification reviews")
        try:
            verifications=sb.table("envoyersomething_traveller_verifications").select("*").order("submitted_at",desc=True).limit(100).execute().data or []
            if not verifications:
                st.info("Aucun dossier de vérification." if lang=="FR" else "No verification submissions.")
            for verification in verifications:
                listing=sb.table("envoyersomething_travellers").select("id,name,phone,origin_country,origin_city,destination_country,destination_city,travel_date,status").eq("id",verification["traveller_listing_id"]).maybe_single().execute().data
                with st.container(border=True):
                    st.subheader((listing or {}).get("name","Traveller listing"))
                    st.write(str(verification.get("document_type"))+" · "+str((listing or {}).get("travel_date","")))
                    st.write("Proche : "+str(verification.get("next_of_kin_name"))+" · "+str(verification.get("next_of_kin_phone")))
                    st.caption("Les contrôles automatiques vérifient la présence, le format et la taille des fichiers. Ils ne confirment pas l’authenticité du document ni l’identité du titulaire." if lang=="FR" else "Automatic checks validate file presence, format and size. They do not confirm document authenticity or the holder's identity.")
                    doc_url = photo_url = None
                    if verification.get("retention_test_record"):
                        st.info("Dossier fictif de test — aucun fichier réel n’est associé." if lang=="FR" else "Synthetic test record — no real files are attached.")
                    else:
                        try:
                            doc_url=private_signed_url(verification["document_object_path"])
                        except Exception as file_error:
                            st.warning(("Document privé indisponible : " if lang=="FR" else "Private document unavailable: ")+str(file_error))
                        try:
                            photo_url=private_signed_url(verification["profile_photo_object_path"])
                        except Exception as file_error:
                            st.warning(("Photo privée indisponible : " if lang=="FR" else "Private photo unavailable: ")+str(file_error))
                    link_a,link_b=st.columns(2)
                    with link_a:
                        if doc_url: st.link_button("Ouvrir le document privé" if lang=="FR" else "Open private document",doc_url,use_container_width=True)
                    with link_b:
                        if photo_url: st.link_button("Ouvrir la photo de profil" if lang=="FR" else "Open profile photo",photo_url,use_container_width=True)
                    st.caption("Statut : "+str(verification.get("status"))+" · Conservation jusqu’au "+str(verification.get("retention_until")))
                    if verification.get("dispute_hold"):
                        st.warning("Conservation suspendue : litige ouvert." if lang=="FR" else "Retention paused: dispute hold is active.")
                    else:
                        st.caption("Conservation automatique active ; suppression après la date limite si aucun litige n’est ouvert." if lang=="FR" else "Automatic retention is active; data is deleted after the deadline if no dispute is open.")
                    dispute_note=st.text_input("Motif / note du litige" if lang=="FR" else "Dispute reason / note",key="dispute_note_"+str(verification["id"]),value=verification.get("dispute_note") or "")
                    if verification.get("dispute_hold"):
                        if st.button("Clôturer le litige et reprendre la conservation" if lang=="FR" else "Close dispute and resume retention",key="close_dispute_"+str(verification["id"]),use_container_width=True):
                            sb.table("envoyersomething_traveller_verifications").update({"dispute_hold":False,"dispute_closed_at":datetime.utcnow().isoformat(),"dispute_note":dispute_note.strip() or None}).eq("id",verification["id"]).execute()
                            sb.table("envoyersomething_admin_audit").insert({"action":"dispute_hold_released","entity":"traveller_verification","record_id":str(verification["id"]),"details":{"retention_until":str(verification.get("retention_until"))}}).execute()
                            st.rerun()
                    else:
                        if st.button("Ouvrir un litige / suspendre la suppression" if lang=="FR" else "Open dispute / pause deletion",key="open_dispute_"+str(verification["id"]),use_container_width=True):
                            if not dispute_note.strip():
                                st.error("Ajoutez un motif avant d’ouvrir le litige." if lang=="FR" else "Enter a reason before opening a dispute.")
                            else:
                                sb.table("envoyersomething_traveller_verifications").update({"dispute_hold":True,"dispute_opened_at":datetime.utcnow().isoformat(),"dispute_note":dispute_note.strip()}).eq("id",verification["id"]).execute()
                                sb.table("envoyersomething_admin_audit").insert({"action":"dispute_hold_opened","entity":"traveller_verification","record_id":str(verification["id"]),"details":{"retention_until":str(verification.get("retention_until"))}}).execute()
                                st.rerun()
                    note=st.text_input("Note interne (facultatif)" if lang=="FR" else "Internal review note (optional)",key="verification_note_"+str(verification["id"]))
                    va,vr=st.columns(2)
                    with va:
                        if st.button("Marquer comme examiné" if lang=="FR" else "Mark documents reviewed",key="review_verification_"+str(verification["id"]),use_container_width=True):
                            sb.table("envoyersomething_traveller_verifications").update({"status":"reviewed","reviewed_at":datetime.utcnow().isoformat(),"reviewed_by":st.session_state.admin_user_id,"review_note":note.strip() or None}).eq("id",verification["id"]).execute()
                            sb.table("envoyersomething_admin_audit").insert({"action":"documents_reviewed","entity":"traveller_verification","record_id":str(verification["id"]),"details":{"listing_id":str(verification["traveller_listing_id"])}}).execute()
                            st.rerun()
                    with vr:
                        if st.button("Rejeter et désactiver l’annonce" if lang=="FR" else "Reject and deactivate listing",key="reject_verification_"+str(verification["id"]),use_container_width=True):
                            sb.table("envoyersomething_traveller_verifications").update({"status":"rejected","reviewed_at":datetime.utcnow().isoformat(),"reviewed_by":st.session_state.admin_user_id,"review_note":note.strip() or None}).eq("id",verification["id"]).execute()
                            sb.table("envoyersomething_travellers").update({"status":"inactive"}).eq("id",verification["traveller_listing_id"]).execute()
                            sb.table("envoyersomething_admin_audit").insert({"action":"verification_rejected","entity":"traveller_verification","record_id":str(verification["id"]),"details":{"listing_id":str(verification["traveller_listing_id"])}}).execute()
                            st.rerun()
        except Exception as e:
            st.error(("Erreur de chargement des vérifications : " if lang=="FR" else "Could not load verification records: ")+str(e))
        st.markdown("### Offres professionnelles en attente" if lang == "FR" else "### Pending professional offers")
        try:
            offers = sb.table("envoyersomething_professional_groupage").select("*").eq("status","pending").order("created_at",desc=True).execute().data or []
            if not offers:
                st.info("Aucune offre en attente." if lang == "FR" else "No pending offers.")
            for offer in offers:
                with st.container(border=True):
                    st.subheader(str(offer.get("company_name","")))
                    st.write(str(offer.get("origin_country"))+" · "+str(offer.get("origin_city"))+" → "+str(offer.get("destination_country"))+" · "+str(offer.get("destination_city")))
                    st.write(str(offer.get("contact_person",""))+" · "+str(offer.get("contact_phone","")))
                    st.write(str(offer.get("price_per_kg"))+" "+str(offer.get("currency"))+"/kg · "+str(offer.get("available_capacity_kg"))+" kg")
                    ac, rc = st.columns(2)
                    with ac:
                        if st.button("Approuver" if lang == "FR" else "Approve",key="approve_group_"+str(offer["id"]),use_container_width=True):
                            sb.table("envoyersomething_professional_groupage").update({"status":"approved","updated_at":datetime.utcnow().isoformat()}).eq("id",offer["id"]).execute()
                            sb.table("envoyersomething_admin_audit").insert({"action":"approve","entity":"professional_groupage","record_id":str(offer["id"]),"details":{"status":"approved"}}).execute()
                            st.rerun()
                    with rc:
                        if st.button("Refuser" if lang == "FR" else "Reject",key="reject_group_"+str(offer["id"]),use_container_width=True):
                            sb.table("envoyersomething_professional_groupage").update({"status":"rejected","updated_at":datetime.utcnow().isoformat()}).eq("id",offer["id"]).execute()
                            sb.table("envoyersomething_admin_audit").insert({"action":"reject","entity":"professional_groupage","record_id":str(offer["id"]),"details":{"status":"rejected"}}).execute()
                            st.rerun()
        except Exception as e:
            st.error("Erreur de chargement des offres : "+str(e))
        for table, label in [("envoyersomething_parcels","Colis"),("envoyersomething_travellers","Voyageurs")]:
            st.markdown("### "+(label+" — modération" if lang == "FR" else label+" — moderation"))
            try:
                rows = sb.table(table).select("id,name,phone,status,expires_on,created_at").order("created_at",desc=True).limit(50).execute().data or []
                if not rows:
                    st.info("Aucune annonce." if lang == "FR" else "No listings.")
                for row in rows:
                    with st.container(border=True):
                        st.write(str(row.get("name",""))+" · "+str(row.get("phone",""))+" · "+str(row.get("status","")))
                        target = "inactive" if row.get("status") == "active" else "active"
                        action_label = ("Désactiver" if target == "inactive" else "Réactiver") if lang == "FR" else ("Deactivate" if target == "inactive" else "Reactivate")
                        if st.button(action_label,key="moderate_"+table+"_"+str(row["id"])):
                            sb.table(table).update({"status":target}).eq("id",row["id"]).execute()
                            sb.table("envoyersomething_admin_audit").insert({"action":target,"entity":table,"record_id":str(row["id"]),"details":{"status":target}}).execute()
                            st.rerun()
            except Exception as e:
                st.error("Erreur de modération : "+str(e))

elif page == "sender":
    st.markdown(f'<div class="section">{t["sender"]}</div>',unsafe_allow_html=True)

    name=st.text_input(t["name"])
    phone=st.text_input(t["phone"],placeholder="+241... / +33... / +27...")
    origin,destination,origin_city,destination_city=select_route("parcel")
    weight=optional_positive_number(t["weight"],"parcel_weight","e.g. 2.5")
    recipient=st.text_input(t["recipient"])
    recipient_phone=st.text_input(t["recipient_phone"])
    dates=[st.date_input(t["dates"]+" 1",value=None),st.date_input(t["dates"]+" 2",value=None),st.date_input(t["dates"]+" 3",value=None)]
    photo=st.file_uploader(t["photo"],type=["jpg","jpeg","png","webp"])
    description=st.text_area(t["description"])
    offer=st.number_input(t["offer"],min_value=0.0,step=1.0)
    currency=currency_for(origin)
    st.info(t["listing_currency"]+": "+currency)
    consent=st.checkbox(t["consent"])
    submit=st.button(t["publish"],use_container_width=True,type="primary")
    if submit:
        preferred_dates=sorted(set(d.isoformat() for d in dates if d))
        if not all([name.strip(),valid_phone(phone),recipient.strip(),valid_phone(recipient_phone),description.strip(),preferred_dates,consent,origin_city,destination_city]) or weight == -1:
            st.error(t["required"])
        elif any(date.fromisoformat(d)<date.today() for d in preferred_dates):
            st.error(t["select_dates"])
        elif not route_active(origin,destination):
            st.error(t["route_error"])
        else:
            try:
                photo_url=None
                if photo:
                    ext=photo.name.rsplit(".",1)[-1].lower()
                    path="parcels/"+datetime.utcnow().strftime("%Y%m%d%H%M%S%f")+"."+ext
                    sb.storage.from_(BUCKET).upload(path,photo.getvalue(),{"content-type":photo.type,"upsert":"false"})
                    photo_url=sb.storage.from_(BUCKET).get_public_url(path)
                result=sb.table("envoyersomething_parcels").insert({
                    "name":name.strip(),"phone":phone.strip(),"weight_kg":weight,"recipient_name":recipient.strip(),
                    "recipient_phone":recipient_phone.strip(),"destination":destination,"origin_country":origin,"origin_city":origin_city.strip(),
                    "destination_country":destination,"destination_city":destination_city.strip(),"preferred_dates":preferred_dates,
                    "photo_url":photo_url,"description":description.strip(),"offer_per_kg":offer if offer>0 else None,
                    "currency":currency,"expires_on":max(preferred_dates),"status":"active"
                }).execute()
                st.success(t["success"])
                st.info("Listing reference: "+str(result.data[0]["id"]))
            except Exception as e:
                st.error("Could not publish: "+str(e))

elif page == "carrier":
    st.markdown(f'<div class="section">{t["carrier"]}</div>',unsafe_allow_html=True)
    st.info("Les pièces sont privées et accessibles uniquement à l’équipe autorisée pour les contrôles et litiges. Aucune pièce d’identité ni information du proche ne sera affichée aux expéditeurs." if lang == "FR" else "Documents are private and accessible only to authorised staff for checks and disputes. Identity documents and next-of-kin details are never shown to parcel senders.")
    name=st.text_input(t["name"])
    phone=st.text_input(t["phone"],placeholder="+241... / +33... / +27...")
    origin,destination,origin_city,destination_city=select_route("traveller")
    capacity=optional_positive_number(t["capacity"],"traveller_capacity","e.g. 20")
    travel_date=st.date_input(t["travel_date"],min_value=date.today())
    travel_time=st.time_input(t["travel_time"],value=None)
    rate=optional_positive_number(t["rate"],"traveller_rate","e.g. 10")
    currency=currency_for(origin)
    st.info(t["listing_currency"]+": "+currency)
    st.markdown("### Pièce de voyage / Travel document" if lang == "FR" else "### Travel document")
    doc_labels = {
        "Passeport / Passport":"passport",
        "Carte nationale d’identité / National ID":"national_id",
        "Document de voyage délivré par une ambassade / Embassy travel document":"embassy_travel_document"
    }
    doc_label = st.selectbox("Type de document" if lang == "FR" else "Document type", list(doc_labels.keys()))
    doc_camera = st.camera_input("Photographiez votre document avec votre téléphone (facultatif si vous téléversez un PDF)" if lang == "FR" else "Take a photo of your document with your phone (optional if uploading a PDF)", key="traveller_document_camera")
    doc_upload = st.file_uploader("Ou téléversez une photo/PDF du document" if lang == "FR" else "Or upload a document photo/PDF",type=["jpg","jpeg","png","webp","pdf"],key="traveller_document_upload")
    st.markdown("### Photo de profil" if lang == "FR" else "### Profile photo")
    profile_photo = st.camera_input("Prenez une photo claire directement avec la caméra de votre téléphone" if lang == "FR" else "Take a clear photo directly with your phone camera",key="traveller_profile_camera")
    st.markdown("### Personne à contacter en cas d’urgence" if lang == "FR" else "### Emergency next of kin")
    next_of_kin_name = st.text_input("Nom complet du proche" if lang == "FR" else "Next-of-kin full name",key="traveller_kin_name")
    next_of_kin_phone = st.text_input("Téléphone du proche" if lang == "FR" else "Next-of-kin phone number",key="traveller_kin_phone")
    st.caption("Les documents seront conservés pendant 30 jours après la date prévue du voyage, sauf en cas de litige signalé." if lang == "FR" else "Documents are retained for 30 days after the scheduled travel date unless a dispute is recorded.")
    consent=st.checkbox(("Je confirme que les informations sont exactes et consens au traitement sécurisé de ces documents pour la sécurité et la gestion des litiges." if lang == "FR" else "I confirm the information is accurate and consent to secure processing of these documents for safety and dispute handling."),key="traveller_verification_consent")
    submit=st.button(t["publish"],use_container_width=True,type="primary")
    if submit:
        doc_file = doc_camera if doc_camera is not None else doc_upload
        doc_data = doc_file.getvalue() if doc_file is not None else None
        doc_mime = ("image/jpeg" if doc_camera is not None else getattr(doc_upload,"type","")) if doc_file is not None else ""
        profile_data = profile_photo.getvalue() if profile_photo is not None else None
        profile_mime = getattr(profile_photo,"type","image/jpeg") if profile_photo is not None else ""
        if not all([name.strip(),valid_phone(phone),consent,origin_city,destination_city,next_of_kin_name.strip(),valid_phone(next_of_kin_phone)]) or capacity == -1 or rate == -1 or not doc_data or not profile_data:
            st.error("Complétez les champs, fournissez le document et la photo prise par caméra, puis acceptez le consentement." if lang == "FR" else "Complete all fields, provide the document and camera photo, and accept the consent.")
        elif len(doc_data)>8*1024*1024 or len(profile_data)>8*1024*1024:
            st.error("Chaque fichier doit faire 8 Mo maximum." if lang == "FR" else "Each file must be 8 MB or smaller.")
        elif travel_date<date.today():
            st.error(t["select_dates"])
        elif not route_active(origin,destination):
            st.error(t["route_error"])
        else:
            uploaded_paths=[]
            traveller_id=None
            try:
                if doc_mime not in ("image/jpeg","image/png","image/webp","application/pdf") or profile_mime not in ("image/jpeg","image/png","image/webp"):
                    raise ValueError("Unsupported file format.")
                traveller_result=sb.table("envoyersomething_travellers").insert({
                    "name":name.strip(),"phone":phone.strip(),"capacity_kg":capacity,"destination":destination,
                    "origin_country":origin,"origin_city":origin_city.strip(),"destination_country":destination,
                    "destination_city":destination_city.strip(),"travel_date":travel_date.isoformat(),
                    "travel_time":travel_time.strftime("%H:%M") if travel_time else None,"rate_per_kg":rate,
                    "currency":currency,"expires_on":travel_date.isoformat(),"status":"active"
                }).execute()
                traveller_id=traveller_result.data[0]["id"]
                verification_id=str(uuid4())
                doc_ext = "pdf" if doc_mime=="application/pdf" else ("jpg" if doc_mime=="image/jpeg" else doc_mime.split("/")[-1])
                profile_ext = "jpg" if profile_mime=="image/jpeg" else profile_mime.split("/")[-1]
                doc_path=f"travellers/{traveller_id}/{verification_id}/travel-document.{doc_ext}"
                profile_path=f"travellers/{traveller_id}/{verification_id}/profile-photo.{profile_ext}"
                upload_private_verification(doc_path,doc_data,doc_mime)
                uploaded_paths.append(doc_path)
                upload_private_verification(profile_path,profile_data,profile_mime)
                uploaded_paths.append(profile_path)
                checks={"document_present":True,"document_type_selected":True,"document_format_allowed":True,"document_size_within_limit":True,"profile_photo_captured":True,"profile_photo_format_allowed":True,"next_of_kin_complete":True,"consent_recorded":True,"identity_authentication":"not_performed"}
                sb.table("envoyersomething_traveller_verifications").insert({
                    "traveller_listing_id":traveller_id,"document_type":doc_labels[doc_label],
                    "document_object_path":doc_path,"document_mime_type":doc_mime,"document_size_bytes":len(doc_data),
                    "profile_photo_object_path":profile_path,"profile_photo_mime_type":profile_mime,"profile_photo_size_bytes":len(profile_data),
                    "next_of_kin_name":next_of_kin_name.strip(),"next_of_kin_phone":next_of_kin_phone.strip(),
                    "status":"submitted","automatic_checks":checks,"consent_at":datetime.utcnow().isoformat(),
                    "retention_until":(travel_date+timedelta(days=30)).isoformat()
                }).execute()
                st.success("Votre annonce a été publiée. Vos documents ont été reçus et les contrôles automatiques de complétude ont réussi. Cela ne constitue pas une authentification officielle de votre identité." if lang == "FR" else "Your listing has been published. Your documents were received and automatic completeness checks passed. This is not official identity authentication.")
                st.info("Référence de l’annonce : "+str(traveller_id))
            except Exception as e:
                if uploaded_paths:
                    try: sb.storage.from_(VERIFICATION_BUCKET).remove(uploaded_paths)
                    except Exception: pass
                if traveller_id:
                    try: sb.table("envoyersomething_travellers").delete().eq("id",traveller_id).execute()
                    except Exception: pass
                st.error(("Impossible de publier l’annonce et les documents. Vérifiez la configuration du stockage privé. Détail : " if lang == "FR" else "Could not publish the listing and documents. Check private storage configuration. Details: ")+str(e))

elif page == "find_carrier":
    st.markdown(f'<div class="section">{t["find_carrier"]}</div>',unsafe_allow_html=True)

    origin,destination,origin_city,destination_city=select_route("find_carrier")
    kg=st.number_input(t["parcel_kg"],min_value=.1,step=.5)
    dates=[st.date_input("Date 1 (required)",value=None),st.date_input("Date 2 (optional)",value=None),st.date_input("Date 3 (optional)",value=None)]
    go=st.button(t["search"],type="primary",use_container_width=True)
    if go:
        search_dates={d.isoformat() for d in dates if d}
        if not search_dates:
            st.warning(t["select_dates"])
            st.session_state.pop("find_carrier_results",None)
        elif not route_active(origin,destination):
            st.warning(t["route_error"])
            st.session_state.pop("find_carrier_results",None)
        else:
            rows=[r for r in active("envoyersomething_travellers")
                  if r.get("origin_country")==origin and r.get("destination_country")==destination
                  and (r.get("capacity_kg") is None or float(r["capacity_kg"])>=kg) and r["travel_date"] in search_dates
                  and (not origin_city or r.get("origin_city")==origin_city)
                  and (not destination_city or r.get("destination_city")==destination_city)]
            st.session_state["find_carrier_results"] = {
                "rows": rows,
                "origin": origin,
                "destination": destination
            }

    # Keep search results on screen across Streamlit reruns so opening trust
    # information does not erase the results before the acknowledgement panel renders.
    saved_results = st.session_state.get("find_carrier_results")
    if saved_results:
        rows = saved_results["rows"]
        st.markdown(f'### {t["matches"]} ({len(rows)})')
        if not rows:
            st.info(t["none"])
        for r in rows:
            with st.container(border=True):
                st.subheader("✈️ "+r["name"])
                st.write(f'{flag(saved_results["origin"])} {r.get("origin_city")} → {flag(saved_results["destination"])} {r.get("destination_city")}')
                st.write(r["travel_date"],r.get("travel_time") or "")
                st.write(t["available"]+": "+(str(r["capacity_kg"])+" kg" if r.get("capacity_kg") is not None else "Not specified"))
                st.write(t["price"]+": "+(format_currency(r["currency"],float(r["rate_per_kg"]))+"/kg" if r.get("rate_per_kg") is not None else "Contact traveller"))
                render_traveller_contact(r)

elif page == "find_parcel":
    st.markdown(f'<div class="section">{t["find_parcel"]}</div>',unsafe_allow_html=True)

    origin,destination,origin_city,destination_city=select_route("find_parcel")
    capacity=st.number_input(t["min_capacity"],min_value=.1,step=.5)
    dates=[st.date_input("Date 1 (required)",value=None),st.date_input("Date 2 (optional)",value=None),st.date_input("Date 3 (optional)",value=None)]
    message_language = choose_message_language("find_parcel")
    go=st.button(t["search"],type="primary",use_container_width=True)
    if go:
        search_dates={d.isoformat() for d in dates if d}
        if not search_dates:
            st.warning(t["select_dates"])
        elif not route_active(origin,destination):
            st.warning(t["route_error"])
        else:
            rows=[r for r in active("envoyersomething_parcels")
                  if r.get("origin_country")==origin and r.get("destination_country")==destination
                  and (r.get("weight_kg") is None or float(r["weight_kg"])<=capacity)
                  and search_dates.intersection(r.get("preferred_dates") or [])
                  and (not origin_city or r.get("origin_city")==origin_city)
                  and (not destination_city or r.get("destination_city")==destination_city)]
            st.markdown(f'### {t["matches"]} ({len(rows)})')
            if not rows:st.info(t["none"])
            for r in rows:
                with st.container(border=True):
                    st.subheader("📦 "+r["name"])
                    st.write(f'{flag(origin)} {r.get("origin_city")} → {flag(destination)} {r.get("destination_city")}')
                    st.write(t["weight"]+": "+(str(r["weight_kg"])+" kg" if r.get("weight_kg") is not None else "Not specified"))
                    st.write(t["dates"]+": "+", ".join(r["preferred_dates"]))
                    st.write(t["description"]+": "+r["description"])
                    if r.get("photo_url"):st.image(r["photo_url"],width=220)
                    st.write(t["recipient"]+": "+r["recipient_name"]+" · "+r["recipient_phone"])
                    if r.get("offer_per_kg"):st.write(t["offer"]+": "+format_currency(r["currency"],float(r["offer_per_kg"]))+"/kg")
                    st.link_button(t["contact"],wa(r["phone"],contact_message("parcel",message_language)))

elif page == "how":
    st.markdown(f'<div class="section">{t["how"]}</div>',unsafe_allow_html=True)
    for i,step in enumerate(t["steps"],1):st.markdown(f"**{i}.** {step}")
    st.warning(t["safety"])
elif page == "ads":
    st.markdown(f'<div class="section">{t["ad_title"]}</div><p>{t["ad_sub"]}</p>',unsafe_allow_html=True)
    cols=st.columns(3)
    for i in range(1,7):
        with cols[(i-1)%3]:st.markdown(f'<div class="ad"><b>ESPACE {i:02d}</b><p>Emplacement disponible</p></div>',unsafe_allow_html=True)
    st.link_button(t["book"],wa(SUPPORT,"Bonjour, je souhaite réserver un espace publicitaire sur EnvoyerSomething."),use_container_width=True)

st.markdown("---")
st.caption(f'© {date.today().year} EnvoyerSomething · {t["footer"]}')
st.caption(t["safety"])
support_language = choose_message_language("support")
support_message = (
    "Bonjour, j'ai besoin d'assistance concernant EnvoyerSomething."
    if support_language == "Français"
    else "Hello, I need assistance with EnvoyerSomething."
)
st.link_button("💬 "+t["support"],wa(SUPPORT,support_message))

if page != "home":
    st.markdown("---")
    back_col, home_col = st.columns(2)
    with back_col:
        if st.button("← Retour" if lang == "FR" else "← Back", key="page_back", use_container_width=True):
            go_back()
            st.rerun()
    with home_col:
        if st.button("⌂ Accueil" if lang == "FR" else "⌂ Home", key="page_home", use_container_width=True):
            st.session_state.page_history = []
            st.session_state.page = "home"
            st.rerun()
