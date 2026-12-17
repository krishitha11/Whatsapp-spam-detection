import html
import re
from datetime import datetime
from urllib.parse import urlparse

import streamlit as st

st.set_page_config(page_title="SpamShield", page_icon="🛡️", layout="wide")

WEIGHTS = {"urgent": 30, "blocked": 28, "verify": 25, "login": 18, "bank": 15,
           "account": 10, "password": 22, "otp": 25, "winner": 30, "prize": 30,
           "free": 15, "click": 15, "claim": 22, "kyc": 25}
LINK = re.compile(r"(?:https?://|www\.)\S+", re.I)
SAMPLES = [
    ("Maya", "Hey! Are we still meeting at the library after class?"),
    ("Campus Updates", "Reminder: the robotics club meets in Lab 204 at 4 PM today."),
    ("Unknown number", "URGENT: Your bank account will be blocked today. Verify now at http://secure-bank-login.example.net"),
    ("Riya", "Lunch at 1? I saved you a seat near the window."),
    ("Unknown number", "Congratulations! You are a winner. Click to claim your free prize: http://win-prize.example.com"),
]


def link_checks(url):
    """Looks only at the text of the link. The link is never opened."""
    host = urlparse(url if "://" in url else "http://" + url).netloc.lower()
    found = []
    if url.lower().startswith("http://"):
        found.append("Does not use HTTPS")
    if host.count("-") >= 1:
        found.append("Domain name contains hyphens")
    if any(w in host for w in ("login", "secure", "verify", "bank", "prize")):
        found.append("Domain uses a bait word")
    return found


def analyse(text):
    """Rule-based scorer. Replace this with your model if you have one."""
    words = set(re.findall(r"[a-z]+", LINK.sub(" ", text.lower())))
    reasons = {w: p for w, p in WEIGHTS.items() if w in words}
    links = [u.rstrip(".,!?)") for u in LINK.findall(text)]
    if any(link_checks(u) for u in links):
        reasons["suspicious link"] = 30
    return min(sum(reasons.values()), 99), reasons, links


PLAIN = [
    (("urgent",), "It rushes you, so you act before you think."),
    (("blocked",), "It threatens that something will be blocked, to scare you."),
    (("verify", "login", "password", "otp", "kyc"), "It asks you to confirm or share login details."),
    (("bank", "account"), "It talks about your bank or account, a common target for scams."),
    (("winner", "prize", "free", "claim"), "It promises a reward that you did not ask for."),
    (("click",), "It pushes you to click something."),
    (("suspicious link",), "It has a link that looks unsafe. Do not open it."),
]


def explain(reasons):
    return [line for keys, line in PLAIN if any(k in reasons for k in keys)]


def status(score, threshold):
    if score >= threshold:
        return "Spam"
    return "Not sure" if score >= threshold / 2 else "Safe"


def add(sender, text):
    st.session_state.chat.append((sender, text, datetime.now().strftime("%I:%M %p")))


def highlight(text):
    safe = html.escape(text)
    pattern = r"\b(" + "|".join(WEIGHTS) + r")\b"
    return re.sub(pattern, r"<mark>\1</mark>", safe, flags=re.I)


if "chat" not in st.session_state:
    st.session_state.chat = []
    for s, t in SAMPLES[:3]:
        add(s, t)
    st.session_state.next = 3

st.markdown("""<style>
.stApp {background:#F4F7F6; color:#1D2B28}
[data-testid="stSidebar"] {background:#FFFFFF}
[data-testid="stSidebar"] * , h1, h2, h3, label p {color:#1D2B28}
.msg {background:#fff; border-left:5px solid #2E9E5B; border-radius:10px;
      padding:10px 14px; margin-bottom:10px; color:#1D2B28; overflow-wrap:anywhere}
.msg.bad {background:#FDEDEC; border-left-color:#C9372C}
.msg.off {border-left-color:#B8C4C1}
.msg b {color:#1F5C52; font-size:.85rem}
.msg small {display:block; margin-top:6px; color:#5F6F6B}
.ring {width:150px; height:150px; border-radius:50%; margin:0 auto 10px;
       display:flex; align-items:center; justify-content:center}
.ring div {width:118px; height:118px; border-radius:50%; background:#fff; color:#1D2B28;
           display:flex; align-items:center; justify-content:center; font:700 2rem sans-serif}
mark {background:#F9C9C4; border-radius:4px; padding:0 3px}
.bar {height:8px; background:#C9372C; border-radius:4px; margin-bottom:8px}
.hero {background:#1F5C52; border-radius:16px; padding:20px 24px; margin-bottom:12px;
       display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:10px}
.hero, .hero * {color:#fff !important}
.hero span {border:1px solid #ffffff80; border-radius:99px; padding:4px 14px}
.stat {background:#fff; border-radius:12px; padding:10px 16px; border-top:4px solid; color:#1D2B28}
.stat b {display:block; font-size:1.8rem}
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;600;800&display=swap');
.stApp, .stApp p, .stApp h1, .stApp h2, .stApp h3, .stApp button p {font-family:'Plus Jakarta Sans',sans-serif}
.stApp {background:linear-gradient(160deg,#E3F6F0 0%,#F7F9FC 45%,#EEF0FF 100%)}
[data-testid="stHeader"] {background:transparent}
[data-testid="stSidebar"] {background:#0F2F2A}
[data-testid="stSidebar"] :is(h1,h2,h3,p,label,span) {color:#E8F7F2}
[data-testid="stSidebar"] button p {color:#0F2F2A}
.hero {background:linear-gradient(120deg,#0F3D35,#168A72 60%,#3BB8A0); border-radius:22px;
       padding:28px 32px; box-shadow:0 14px 34px #0F3D3540}
.hero h2 {font-size:2.3rem; font-weight:800; padding:0 0 4px}
.stButton > button {background:#fff; color:#0F3D35; border:none; border-radius:99px;
       box-shadow:0 4px 14px #0F3D3522; font-weight:600}
.stButton > button:hover {background:#168A72; color:#fff}
.stat {border-radius:18px; padding:14px 20px; box-shadow:0 8px 22px #1D2B2814; margin-bottom:8px}
.stat b {font-size:2.3rem; font-weight:800}
.msg {border-radius:4px 18px 18px 18px; padding:13px 18px; box-shadow:0 4px 12px #1D2B2812}
.ring {width:170px; height:170px; box-shadow:0 10px 30px #1D2B2826}
.ring div {width:132px; height:132px; font-size:2.6rem}
.bar {border-radius:99px}
</style>""", unsafe_allow_html=True)

with st.sidebar:
    st.title("🛡️ SpamShield")
    on = st.toggle("Detection", value=True)
    limit = st.slider("Sensitivity", 0, 100, 50,
                      help="Higher catches more, with more false alarms.")
    threshold = 90 - int(limit * 0.8)
    st.subheader("How it works")
    st.write("Each message is scored from its wording and the look of its links. "
             "Links are never opened.")
new = st.chat_input("Paste a message to check it")
if new:
    add("You pasted", new)

st.markdown(f'<div class="hero"><div><h2>🛡️ WHATSAPP SPAM DETECTION</h2>Paste or receive a message and see '
            f'whether it is safe, and why.</div><span>● Detection {"on" if on else "off"}</span></div>',
            unsafe_allow_html=True)

b1, b2, _ = st.columns([2, 1, 3])
if b1.button("Receive next message", use_container_width=True):
    add(*SAMPLES[st.session_state.next % len(SAMPLES)])
    st.session_state.next += 1
if b2.button("Reset chat", use_container_width=True):
    del st.session_state["chat"]
    st.rerun()

found = [status(analyse(m[1])[0], threshold) for m in st.session_state.chat] if on else []
cards = [("Messages", len(st.session_state.chat), "#2F6F9F"), ("Safe", found.count("Safe"), "#2E9E5B"),
         ("Spam", found.count("Spam"), "#C9372C"), ("Not sure", found.count("Not sure"), "#E5A100")]
for col, (label, count, shade) in zip(st.columns(4), cards):
    col.markdown(f'<div class="stat" style="border-top-color:{shade}">{label}<b>{count}</b></div>',
                 unsafe_allow_html=True)

left, right = st.columns([3, 2], gap="large")

with left:
    st.subheader("Campus & friends")
    with st.container(height=520):
        for sender, text, when in st.session_state.chat:
            score = analyse(text)[0]
            bad = score >= threshold
            if not on:
                css, note = "off", "Not checked"
            elif bad:
                css, note = "bad", f"⚠ Likely spam · risk score {score}"
            else:
                css, note = "", f"✓ No strong warning signs · risk score {score}"
                if status(score, threshold) == "Not sure":
                    note = f"? Not sure · risk score {score}"
            st.markdown(f'<div class="msg {css}"><b>{html.escape(sender)}</b><br>'
                        f'{html.escape(text)}<small>{note} · {when}</small></div>',
                        unsafe_allow_html=True)

with right:
    st.subheader("Message analysis")
    chat = st.session_state.chat
    if not on:
        st.info("Turn detection on to see the analysis.")
    else:
        flagged = [i for i, m in enumerate(chat) if analyse(m[1])[0] >= threshold]
        newest = len(chat) - 1
        default = newest if chat[-1][0] == "You pasted" or not flagged else flagged[-1]
        chosen = st.selectbox("Choose a message", range(len(chat)), index=default,
                              format_func=lambda i: f"{chat[i][0]}: {chat[i][1][:40]}")
        pick = chat[chosen]
        score, reasons, links = analyse(pick[1])
        bad = score >= threshold
        color = "#C9372C" if bad else "#2E9E5B"
        st.markdown(f'<div class="ring" style="background:conic-gradient({color} {score}%,#DDE5E3 0)">'
                    f'<div>{score}</div></div>', unsafe_allow_html=True)
        st.markdown(f"**{ {'Spam': 'Likely spam or phishing', 'Not sure': 'Not sure, be careful', 'Safe': 'Looks okay'}[status(score, threshold)] }**")
        st.markdown(f'<div class="msg {"bad" if bad else ""}">{highlight(pick[1])}</div>',
                    unsafe_allow_html=True)
        heading = {"Spam": "Why this is spam", "Not sure": "Why to be careful",
                   "Safe": "Why it looks okay"}[status(score, threshold)]
        st.markdown(f"**{heading}**")
        for line in explain(reasons) or ["None of the common warning signs were found."]:
            st.write("• " + line)
        if links:
            st.markdown("**Link check**")
            for url in links:
                st.code(url, language=None)
                for problem in link_checks(url) or ["No obvious problems in the link text"]:
                    st.write("• " + problem)

        st.markdown("**Tricks used in this message**")
        tricks = {"⏰ Hurry": ("urgent",), "😨 Fear": ("blocked",), "🎁 Greed": ("winner", "prize", "free", "claim"),
                  "🔑 Asks for details": ("verify", "login", "password", "otp", "kyc"), "🔗 Risky link": ("suspicious link",)}
        for label, keys in tricks.items():
            st.write(("🔴 " if any(k in reasons for k in keys) else "⚪ ") + label)

        if any(k in reasons for k in ("winner", "prize", "claim")):
            kind = "Fake prize scam"
        elif any(k in reasons for k in ("bank", "kyc", "otp", "account")):
            kind = "Fake bank or account alert"
        else:
            kind = "General suspicious message"
        advice = ["Do not tap any link.", "Do not share an OTP, PIN or password.",
                  "Contact the company using its official app or number.", "Block and report the sender."]
        if bad:
            st.error(f"Scam type: {kind}")
            st.markdown("**What you should do**")
            for step in advice:
                st.write("✅ " + step)

        report = "\n".join([f"Message: {pick[1]}", f"Risk score: {score}",
                            f"Result: {status(score, threshold)}", *explain(reasons)])
        st.download_button("Download report", report, "message_report.txt", use_container_width=True)

st.divider()
st.subheader("🎯 Can you spot the scam?")
QUIZ = [("Your OTP is needed to stop your account being closed. Reply now.", True),
        ("Class is moved to Room 12 tomorrow.", False),
        ("You won a free phone! Claim it at www.gift-claim.example.com", True),
        ("Can you send me the notes from today?", False)]
st.session_state.setdefault("q", 0)
question, is_scam = QUIZ[st.session_state.q % len(QUIZ)]
st.info(question)
c1, c2, c3 = st.columns(3)
guess = None
if c1.button("It is a scam", use_container_width=True):
    guess = True
if c2.button("It is safe", use_container_width=True):
    guess = False
if c3.button("Next question", use_container_width=True):
    st.session_state.q += 1
    st.rerun()
if guess is not None:
    if guess == is_scam:
        st.success("Correct!")
    else:
        st.warning("Not quite. It " + ("is a scam." if is_scam else "is safe."))
