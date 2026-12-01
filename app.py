import streamlit as st
from supabase import create_client
from datetime import date, datetime
from urllib.parse import quote
import streamlit.components.v1 as components

st.set_page_config(page_title="EnvoyerSomething", page_icon="✈️", layout="wide")

# Supabase credentials belong in Streamlit secrets, never in source control.
SUPABASE_URL = st.secrets.get("SUPABASE_URL", "")
SUPABASE_KEY = st.secrets.get("SUPABASE_KEY", "")
SUPABASE_BUCKET = st.secrets.get("SUPABASE_BUCKET", "parcel-photos")
SUPPORT_WHATSAPP = "27718726504"

if not SUPABASE_URL or not SUPABASE_KEY:
    st.error("Supabase configuration missing. Add SUPABASE_URL and SUPABASE_KEY to Streamlit secrets.")
    st.stop()

supabase = create_client(SUPABASE_URL, SUPABASE_KEY)

# -------------------- TRANSLATIONS --------------------
TRANSLATIONS = {
    "FR": {
        "home":"Accueil", "sender":"Publier un colis", "carrier":"Publier un voyage",
        "find_carrier":"Trouver un voyageur", "find_parcel":"Trouver un colis",
        "how":"Comment ça marche", "ads":"Publicité",
        "hero":"Votre colis trouve son voyage.",
        "subtitle":"Connectez-vous avec des voyageurs qui disposent d'espace dans leurs bagages. Publiez, recherchez et échangez directement.",
        "send":"J'ai un colis à envoyer", "travel":"Je voyage et j'ai de la place",
        "sender_title":"Publier un colis", "carrier_title":"Publier un voyage",
        "sender_intro":"Présentez votre colis et indiquez jusqu'à trois dates d'envoi possibles.",
        "carrier_intro":"Indiquez votre destination, votre date de voyage et votre capacité disponible.",
        "name":"Nom complet", "phone":"WhatsApp (avec indicatif pays)", "weight":"Poids du colis (kg)",
        "recipient":"Nom du destinataire", "recipient_phone":"WhatsApp du destinataire",
        "destination":"Destination", "date1":"Date préférée 1", "date2":"Date préférée 2",
        "date3":"Date préférée 3", "description":"Description du contenu",
        "photo":"Photo du colis (facultatif)", "offer":"Votre proposition par kg (facultatif)",
        "currency":"Devise", "capacity":"Capacité maximale disponible (kg)",
        "travel_date":"Date du voyage", "travel_time":"Heure de départ (facultatif)",
        "rate":"Tarif souhaité par kg", "publish":"Publier mon annonce",
        "consent":"J'accepte que mes coordonnées soient visibles aux personnes intéressées.",
        "required":"Veuillez remplir les champs obligatoires et accepter l'affichage de vos coordonnées.",
        "success":"Votre annonce a été publiée.", "error":"Publication impossible. Vérifiez les informations.",
        "search":"Rechercher les correspondances", "parcel_kg":"Poids du colis recherché (kg)",
        "capacity_min":"Capacité minimale recherchée (kg)", "matches":"Correspondances disponibles",
        "none":"Aucune correspondance active trouvée.", "contact":"Contacter sur WhatsApp",
        "price":"Tarif par kg", "available":"Capacité disponible", "parcel":"Poids du colis",
        "how_title":"Comment ça marche ?", "step1":"Publiez votre colis ou votre voyage.",
        "step2":"Recherchez par destination, poids et date.",
        "step3":"Consultez les annonces et contactez l'autre partie sur WhatsApp.",
        "step4":"Convenez ensemble du prix, de la remise et de la livraison.",
        "ad_title":"Faites connaître votre entreprise",
        "ad_sub":"Six espaces publicitaires sont disponibles sur EnvoyerSomething.",
        "book_ad":"Réserver un espace publicitaire", "safety":"Sécurité : vérifiez l'identité de l'autre partie, le contenu du colis et les règles douanières avant tout accord. EnvoyerSomething ne garantit ni le transport ni le paiement.",
        "support":"Contacter le support", "footer":"Développé par BILIWAKA MarketSpace",
        "gabon":"Libreville, Gabon", "sa":"Afrique du Sud", "destination":"Destination",
        "dates":"Dates souhaitées (jusqu'à 3)", "listing":"Annonce",
    },
    "EN": {
        "home":"Home", "sender":"List a parcel", "carrier":"List a trip",
        "find_carrier":"Find a traveller", "find_parcel":"Find a parcel",
        "how":"How it works", "ads":"Advertising",
        "hero":"Every parcel finds its journey.",
        "subtitle":"Connect with travellers who have spare luggage capacity. List, search and communicate directly.",
        "send":"I have a parcel to send", "travel":"I'm travelling with spare space",
        "sender_title":"List a parcel", "carrier_title":"List a trip",
        "sender_intro":"Describe your parcel and choose up to three possible sending dates.",
        "carrier_intro":"Share your destination, travel date and available luggage capacity.",
        "name":"Full name", "phone":"WhatsApp (include country code)", "weight":"Parcel weight (kg)",
        "recipient":"Recipient full name", "recipient_phone":"Recipient WhatsApp",
        "destination":"Destination", "date1":"Preferred date 1", "date2":"Preferred date 2",
        "date3":"Preferred date 3", "description":"Parcel contents description",
        "photo":"Parcel photo (optional)", "offer":"Your offer per kg (optional)",
        "currency":"Currency", "capacity":"Maximum available capacity (kg)",
        "travel_date":"Travel date", "travel_time":"Departure time (optional)",
        "rate":"Your requested rate per kg", "publish":"Publish my listing",
        "consent":"I agree that my contact details may be visible to interested users.",
        "required":"Complete required fields and accept contact-detail visibility.",
        "success":"Your listing has been published.", "error":"Could not publish. Check the details.",
        "search":"Find matches", "parcel_kg":"Parcel weight needed (kg)",
        "capacity_min":"Minimum capacity needed (kg)", "matches":"Available matches",
        "none":"No active matches found.", "contact":"Contact on WhatsApp",
        "price":"Rate per kg", "available":"Available capacity", "parcel":"Parcel weight",
        "how_title":"How it works", "step1":"Publish your parcel or your trip.",
        "step2":"Search by destination, weight and date.",
        "step3":"Review listings and contact the other party on WhatsApp.",
        "step4":"Agree together on the price, handover and delivery.",
        "ad_title":"Put your business in the spotlight",
        "ad_sub":"Six advertising spaces are available on EnvoyerSomething.",
        "book_ad":"Book an advertising space", "safety":"Safety: verify the other party's identity, parcel contents and customs requirements before any agreement. EnvoyerSomething does not guarantee transport or payment.",
        "support":"Contact support", "footer":"Developed by BILIWAKA MarketSpace",
        "gabon":"Libreville, Gabon", "sa":"South Africa", "destination":"Destination",
        "dates":"Preferred dates (up to 3)", "listing":"Listing",
    }
}

if "language" not in st.session_state:
    st.session_state.language = "FR"
lang_col, brand_col = st.columns([1, 5])
with lang_col:
    st.session_state.language = st.selectbox("Langue / Language", ["FR", "EN"], index=0 if st.session_state.language == "FR" else 1)
t = TRANSLATIONS[st.session_state.language]

# -------------------- STYLE --------------------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&family=Manrope:wght@600;700;800&display=swap');
html,body,[class*="css"]{font-family:'DM Sans',sans-serif}
.stApp{background:#f5f7fb}
.block-container{max-width:1180px;padding-top:1.2rem}
.brand{font-family:Manrope,sans-serif;font-size:1.65rem;font-weight:800;color:#102a43}
.brand span{color:#d5a33c}
.hero{border-radius:23px;padding:52px 42px;color:#fff;background:linear-gradient(110deg,rgba(8,29,48,.96),rgba(16,54,78,.78)),url('https://images.unsplash.com/photo-1436491865332-7a61a109cc05?auto=format&fit=crop&w=1800&q=85');background-size:cover;background-position:center;margin:14px 0 22px}
.hero .kicker{color:#f2c66d;letter-spacing:1.6px;font-weight:800;font-size:12px}
.hero h1{font-family:Manrope,sans-serif;font-size:clamp(2.1rem,5vw,3.8rem);line-height:1.06;color:#fff;margin:12px 0}
.hero p{max-width:680px;color:#e8eff5;font-size:1.05rem}
.section-title{font-family:Manrope,sans-serif;color:#102a43;font-size:1.6rem;font-weight:800}
.adbox{border:1px dashed #b8c4d0;background:white;border-radius:14px;padding:20px;text-align:center;min-height:110px}
div[data-testid="stForm"]{background:white;padding:18px;border:1px solid #e6ebf0;border-radius:16px}
.stButton>button,.stLinkButton a{border-radius:10px;font-weight:700}
</style>
""", unsafe_allow_html=True)

st.markdown('<div class="brand">Envoyer<span>Something</span> ✈</div>', unsafe_allow_html=True)

# -------------------- HELPERS --------------------
def wa_url(phone, message):
    digits = "".join(c for c in str(phone or "") if c.isdigit())
    return f"https://wa.me/{digits}?text={quote(message)}"

def dest_label(value):
    return t["gabon"] if value == "LBV" else t["sa"]

def active_rows(table):
    # Exclude expired records even if scheduled cleanup has not run yet.
    return supabase.table(table).select("*").eq("status", "active").gte("expires_on", date.today().isoformat()).order("created_at", desc=True).execute().data or []

def cleanup_expired():
    # Opportunistic cleanup; schema.sql also configures scheduled cleanup if pg_cron is available.
    try:
        today = date.today().isoformat()
        supabase.table("parcel_listings").delete().lt("expires_on", today).execute()
        supabase.table("traveller_listings").delete().lt("expires_on", today).execute()
    except Exception:
        pass

def upload_parcel_photo(file):
    if file is None:
        return None
    ext = file.name.rsplit(".", 1)[-1].lower()
    if ext not in {"jpg", "jpeg", "png", "webp"}:
        raise ValueError("Unsupported image type")
    path = f"parcels/{datetime.utcnow().strftime('%Y%m%d%H%M%S%f')}.{ext}"
    supabase.storage.from_(SUPABASE_BUCKET).upload(path, file.getvalue(), {"content-type": file.type, "upsert": "false"})
    return supabase.storage.from_(SUPABASE_BUCKET).get_public_url(path)

def valid_phone(value):
    return len("".join(c for c in value if c.isdigit())) >= 9

def render_carrier(row):
    with st.container(border=True):
        st.markdown(f"### ✈️ {row['name']}")
        st.write(f"**{t['destination']}:** {dest_label(row['destination'])}")
        st.write(f"**{t['travel_date']}:** {row['travel_date']}  {row.get('travel_time') or ''}")
        st.write(f"**{t['available']}:** {row['capacity_kg']} kg")
        st.write(f"**{t['price']}:** {row['rate_per_kg']} {row['currency']}/kg")
        st.link_button(t["contact"], wa_url(row["phone"], f"Hello {row['name']}, I found your traveller listing on EnvoyerSomething and would like to discuss sending a parcel."))

def render_parcel(row):
    with st.container(border=True):
        st.markdown(f"### 📦 {row['name']}")
        st.write(f"**{t['destination']}:** {dest_label(row['destination'])}")
        st.write(f"**{t['parcel']}:** {row['weight_kg']} kg")
        st.write(f"**{t['dates']}:** {', '.join(row.get('preferred_dates') or [])}")
        st.write(f"**{t['description']}:** {row['description']}")
        if row.get("photo_url"):
            st.image(row["photo_url"], width=220)
        st.write(f"**{t['recipient']}:** {row['recipient_name']} · {row['recipient_phone']}")
        if row.get("offer_per_kg"):
            st.write(f"**{t['offer']}:** {row['offer_per_kg']} {row['currency']}/kg")
        st.link_button(t["contact"], wa_url(row["phone"], f"Hello {row['name']}, I found your parcel listing on EnvoyerSomething and would like to discuss carrying it."))

cleanup_expired()

# -------------------- NAVIGATION --------------------
pages = [t["home"], t["sender"], t["carrier"], t["find_carrier"], t["find_parcel"], t["how"], t["ads"]]
page_to_key = {t["home"]:"home", t["sender"]:"sender", t["carrier"]:"carrier", t["find_carrier"]:"find_carrier", t["find_parcel"]:"find_parcel", t["how"]:"how", t["ads"]:"ads"}
if "page_key" not in st.session_state:
    st.session_state.page_key = "home"
nav_cols = st.columns(len(pages))
for col, label in zip(nav_cols, pages):
    with col:
        if st.button(label, key="nav_"+page_to_key[label], use_container_width=True, type="primary" if st.session_state.page_key == page_to_key[label] else "secondary"):
            st.session_state.page_key = page_to_key[label]
            st.rerun()

page = st.session_state.page_key

# -------------------- HOME --------------------
if page == "home":
    st.markdown(f'<div class="hero"><div class="kicker">GABON 🇬🇦 &nbsp; ⇄ &nbsp; SOUTH AFRICA 🇿🇦</div><h1>{t["hero"]}</h1><p>{t["subtitle"]}</p></div>', unsafe_allow_html=True)
    c1, c2 = st.columns(2)
    with c1:
        if st.button("📦  "+t["send"], use_container_width=True, type="primary"):
            st.session_state.page_key = "sender"; st.rerun()
    with c2:
        if st.button("✈️  "+t["travel"], use_container_width=True):
            st.session_state.page_key = "carrier"; st.rerun()

    # Animated promotional banner carousel.
    carousel = """
    <div style="height:155px;overflow:hidden;border-radius:16px;color:white;margin:22px 0">
      <div style="display:flex;width:300%;height:100%;animation:carousel 15s infinite">
       <div style="box-sizing:border-box;width:33.333%;padding:25px 32px;background:linear-gradient(110deg,#102a43,#1d5873)">
        <small style="color:#f2c66d;font-weight:800;letter-spacing:2px">ESPACE PUBLICITAIRE 01</small><h2 style="color:white;margin:8px 0">Faites connaître votre entreprise</h2><p style="margin:0">Touchez les communautés entre le Gabon et l'Afrique du Sud.</p>
       </div>
       <div style="box-sizing:border-box;width:33.333%;padding:25px 32px;background:linear-gradient(110deg,#183b56,#946c2d)">
        <small style="color:#ffe0a0;font-weight:800;letter-spacing:2px">ADVERTISING SPACE 02</small><h2 style="color:white;margin:8px 0">Your service. Our community.</h2><p style="margin:0">Promote your offers to a connected audience.</p>
       </div>
       <div style="box-sizing:border-box;width:33.333%;padding:25px 32px;background:linear-gradient(110deg,#102a43,#315c52)">
        <small style="color:#f2c66d;font-weight:800;letter-spacing:2px">SIX SPACES AVAILABLE</small><h2 style="color:white;margin:8px 0">Réservez votre visibilité</h2><p style="margin:0">Book a promotional space on EnvoyerSomething.</p>
       </div>
      </div>
    </div>
    <style>@keyframes carousel{0%,28%{transform:translateX(0)}33%,61%{transform:translateX(-33.333%)}66%,94%{transform:translateX(-66.666%)}100%{transform:translateX(0)}}</style>
    """
    components.html(carousel, height=170)
    st.markdown(f'<div class="section-title">{t["ad_title"]}</div><p>{t["ad_sub"]}</p>', unsafe_allow_html=True)
    ad_cols = st.columns(3)
    for index in range(1, 7):
        with ad_cols[(index - 1) % 3]:
            st.markdown(f'<div class="adbox"><b>ESPACE PUBLICITAIRE {index:02d}</b><p style="color:#718096">Votre annonce ici / Your ad here</p></div>', unsafe_allow_html=True)
    st.warning(t["safety"])

# -------------------- PUBLISH PARCEL --------------------
elif page == "sender":
    st.markdown(f'<div class="section-title">{t["sender_title"]}</div><p>{t["sender_intro"]}</p>', unsafe_allow_html=True)
    with st.form("parcel_form", clear_on_submit=True):
        left, right = st.columns(2)
        with left:
            name = st.text_input(t["name"])
            phone = st.text_input(t["phone"], placeholder="+241... / +27...")
            weight = st.number_input(t["weight"], min_value=0.1, max_value=1000.0, step=0.5)
            recipient = st.text_input(t["recipient"])
            recipient_phone = st.text_input(t["recipient_phone"])
        with right:
            destination = st.selectbox(t["destination"], ["LBV", "SA"], format_func=dest_label)
            date1 = st.date_input(t["date1"], value=None)
            date2 = st.date_input(t["date2"], value=None)
            date3 = st.date_input(t["date3"], value=None)
            photo = st.file_uploader(t["photo"], type=["jpg", "jpeg", "png", "webp"])
        description = st.text_area(t["description"], max_chars=1000)
        x, y = st.columns(2)
        with x:
            offer = st.number_input(t["offer"], min_value=0.0, step=10.0)
        with y:
            currency = st.selectbox(t["currency"], ["ZAR", "XAF"])
        consent = st.checkbox(t["consent"])
        submitted = st.form_submit_button(t["publish"], use_container_width=True, type="primary")
        if submitted:
            dates = sorted(set(d.isoformat() for d in [date1, date2, date3] if d))
            if not all([name.strip(), valid_phone(phone), recipient.strip(), valid_phone(recipient_phone), description.strip(), dates, consent]):
                st.error(t["required"])
            elif any(date.fromisoformat(d) < date.today() for d in dates):
                st.error("Veuillez sélectionner des dates futures." if lang == "FR" else "Choose future dates.")
            else:
                try:
                    photo_url = upload_parcel_photo(photo)
                    result = supabase.table("parcel_listings").insert({
                        "name":name.strip(), "phone":phone.strip(), "weight_kg":weight,
                        "recipient_name":recipient.strip(), "recipient_phone":recipient_phone.strip(),
                        "destination":destination, "preferred_dates":dates, "photo_url":photo_url,
                        "description":description.strip(), "offer_per_kg":offer if offer > 0 else None,
                        "currency":currency, "expires_on":max(dates), "status":"active"
                    }).execute()
                    st.success(t["success"])
                    st.info(f"Listing reference: {result.data[0]['id']}")
                except Exception as exc:
                    st.error(t["error"]); st.caption(str(exc))

# -------------------- PUBLISH TRIP --------------------
elif page == "carrier":
    st.markdown(f'<div class="section-title">{t["carrier_title"]}</div><p>{t["carrier_intro"]}</p>', unsafe_allow_html=True)
    with st.form("traveller_form", clear_on_submit=True):
        left, right = st.columns(2)
        with left:
            name = st.text_input(t["name"])
            phone = st.text_input(t["phone"], placeholder="+241... / +27...")
            capacity = st.number_input(t["capacity"], min_value=0.1, max_value=1000.0, step=0.5)
        with right:
            destination = st.selectbox(t["destination"], ["LBV", "SA"], format_func=dest_label)
            travel_date = st.date_input(t["travel_date"], min_value=date.today())
            travel_time = st.time_input(t["travel_time"], value=None)
        x, y = st.columns(2)
        with x:
            rate = st.number_input(t["rate"], min_value=0.0, step=10.0)
        with y:
            currency = st.selectbox(t["currency"], ["ZAR", "XAF"])
        consent = st.checkbox(t["consent"])
        submitted = st.form_submit_button(t["publish"], use_container_width=True, type="primary")
        if submitted:
            if not name.strip() or not valid_phone(phone) or rate <= 0 or not consent:
                st.error(t["required"])
            elif travel_date < date.today():
                st.error("Veuillez sélectionner une date future." if lang == "FR" else "Choose a future date.")
            else:
                try:
                    result = supabase.table("traveller_listings").insert({
                        "name":name.strip(), "phone":phone.strip(), "capacity_kg":capacity,
                        "destination":destination, "travel_date":travel_date.isoformat(),
                        "travel_time":travel_time.strftime("%H:%M") if travel_time else None,
                        "rate_per_kg":rate, "currency":currency,
                        "expires_on":travel_date.isoformat(), "status":"active"
                    }).execute()
                    st.success(t["success"])
                    st.info(f"Listing reference: {result.data[0]['id']}")
                except Exception as exc:
                    st.error(t["error"]); st.caption(str(exc))

# -------------------- SEARCH TRAVELLERS --------------------
elif page == "find_carrier":
    st.markdown(f'<div class="section-title">{t["find_carrier"]}</div><p>{t["subtitle"]}</p>', unsafe_allow_html=True)
    with st.form("search_carriers"):
        destination = st.radio(t["destination"], ["LBV", "SA"], format_func=dest_label, horizontal=True)
        parcel_weight = st.number_input(t["parcel_kg"], min_value=0.1, step=0.5)
        dates = [st.date_input(t["date1"], value=None), st.date_input(t["date2"], value=None), st.date_input(t["date3"], value=None)]
        search = st.form_submit_button(t["search"], type="primary", use_container_width=True)
    if search:
        chosen = {d.isoformat() for d in dates if d}
        if not chosen:
            st.warning(t["dates"])
        else:
            matches = [r for r in active_rows("traveller_listings") if r["destination"] == destination and float(r["capacity_kg"]) >= parcel_weight and r["travel_date"] in chosen]
            st.markdown(f"### {t['matches']} ({len(matches)})")
            if not matches: st.info(t["none"])
            for row in matches: render_carrier(row)

# -------------------- SEARCH PARCELS --------------------
elif page == "find_parcel":
    st.markdown(f'<div class="section-title">{t["find_parcel"]}</div><p>{t["subtitle"]}</p>', unsafe_allow_html=True)
    with st.form("search_parcels"):
        destination = st.radio(t["destination"], ["LBV", "SA"], format_func=dest_label, horizontal=True)
        capacity = st.number_input(t["capacity_min"], min_value=0.1, step=0.5)
        dates = [st.date_input(t["date1"], value=None), st.date_input(t["date2"], value=None), st.date_input(t["date3"], value=None)]
        search = st.form_submit_button(t["search"], type="primary", use_container_width=True)
    if search:
        chosen = {d.isoformat() for d in dates if d}
        if not chosen:
            st.warning(t["dates"])
        else:
            matches = [r for r in active_rows("parcel_listings") if r["destination"] == destination and float(r["weight_kg"]) <= capacity and chosen.intersection(r.get("preferred_dates") or [])]
            st.markdown(f"### {t['matches']} ({len(matches)})")
            if not matches: st.info(t["none"])
            for row in matches: render_parcel(row)

# -------------------- HOW IT WORKS --------------------
elif page == "how":
    st.markdown(f'<div class="section-title">{t["how_title"]}</div>', unsafe_allow_html=True)
    for i, key in enumerate(["step1", "step2", "step3", "step4"], 1):
        st.markdown(f"**{i}.** {t[key]}")
    st.warning(t["safety"])

# -------------------- ADVERTISING --------------------
elif page == "ads":
    st.markdown(f'<div class="section-title">{t["ad_title"]}</div><p>{t["ad_sub"]}</p>', unsafe_allow_html=True)
    ad_cols = st.columns(3)
    for index in range(1, 7):
        with ad_cols[(index - 1) % 3]:
            st.markdown(f'<div class="adbox"><b>ESPACE {index:02d}</b><p style="color:#718096">Emplacement publicitaire disponible</p></div>', unsafe_allow_html=True)
    st.link_button(t["book_ad"], wa_url(SUPPORT_WHATSAPP, "Hello, I would like to book an advertising space on EnvoyerSomething."), use_container_width=True)

# -------------------- FOOTER --------------------
st.markdown("---")
f1, f2 = st.columns([4, 1])
with f1:
    st.caption(f"© {date.today().year} EnvoyerSomething · {t['footer']}")
    st.caption(t["safety"])
with f2:
    st.link_button("💬 "+t["support"], wa_url(SUPPORT_WHATSAPP, "Hello, I need support with EnvoyerSomething."), use_container_width=True)
