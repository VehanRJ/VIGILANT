from pathlib import Path

import streamlit as st
from core.vigenere import encrypt as vig_encrypt, decrypt as vig_decrypt
from core.caesar import encrypt as caesar_encrypt, decrypt as caesar_decrypt
from core.rail_fence import encrypt as rail_encrypt, decrypt as rail_decrypt
from core.playfair import encrypt as playfair_encrypt, decrypt as playfair_decrypt
from core.hill import encrypt as hill_encrypt, decrypt as hill_decrypt
from cryptanalysis.frequency import average_column_ic, letter_frequencies, index_of_coincidence
from cryptanalysis.kasiski import kasiski_key_lengths
from cryptanalysis.friedman import estimate_key_length
from cryptanalysis.recovery import recover_vigenere
from utilities.key_generator import generate_vigenere_key
from utilities.report_generator import make_report
from database.history import init_db, save_operation, get_history
import pandas as pd
import plotly.express as px

st.set_page_config(page_title="VIGILANT | Cryptography Lab", page_icon="🔐", layout="wide")
init_db()

css = (Path(__file__).parent / "static" / "style.css").read_text(encoding="utf-8")
st.markdown("<style>{}</style>".format(css), unsafe_allow_html=True)
st.markdown("""
<div class="vigilant-header">
  <div class="vigilant-mark">V</div>
  <div class="vigilant-brand-copy">
    <div class="vigilant-eyebrow">CLASSICAL CRYPTOGRAPHY · LEARNING STUDIO</div>
    <div class="vigilant-title">VIGILANT</div>
    <div class="vigilant-subtitle">Explore historical ciphers and the patterns used to analyse them.</div>
  </div>
  <div class="vigilant-mode"><span class="vigilant-mode-dot"></span> EDUCATIONAL MODE</div>
</div>
<div class="vigilant-notice">
  <span class="vigilant-notice-icon">!</span>
  <span><strong>For learning only.</strong> Classical ciphers are not secure for protecting real-world confidential data.</span>
</div>
""", unsafe_allow_html=True)

with st.sidebar:
    st.markdown("""
    <div class="vigilant-sidebar-brand">
      <div class="vigilant-sidebar-name">VIGILANT</div>
      <div class="vigilant-sidebar-subtitle">A hands-on laboratory for classical ciphers.</div>
    </div>
    """, unsafe_allow_html=True)

pages = ["Dashboard", "Encryption & Decryption", "Cryptanalysis", "Cipher Comparison", "History & Reports", "About"]
page = st.sidebar.radio("Navigation", pages)

def record(algorithm, operation, source, result):
    save_operation(algorithm, operation, source, result)

if page == "Dashboard":
    st.subheader("Your cryptography workspace")
    st.caption("A guided starting point for exploring classical ciphers, running a quick example, and reviewing recent lab activity.")
    history = get_history()
    overview_tab, demo_tab, guide_tab = st.tabs(["Overview", "Quick cipher demo", "Learning guide"])

    with overview_tab:
        c1, c2, c3 = st.columns(3)
        c1.metric("Recent operations", len(history), help="The history view returns up to the latest 200 operations.")
        c2.metric("Classical ciphers", 5, help="Vigenère, Caesar, Rail Fence, Playfair, and Hill.")
        c3.metric("Analysis methods", 5, help="Frequency, Index of Coincidence, Kasiski, Friedman, and heuristic key recovery.")

        st.markdown("#### Lab activity")
        if history:
            history_df = pd.DataFrame(
                history,
                columns=["ID", "Timestamp", "Algorithm", "Operation", "Input preview", "Output preview"],
            )
            activity, latest = st.columns([1.15, 0.85])
            with activity:
                counts = history_df.groupby("Algorithm").size().reset_index(name="Operations")
                chart = px.bar(
                    counts,
                    x="Algorithm",
                    y="Operations",
                    color_discrete_sequence=["#45d6c5"],
                    title="Recent operations by cipher",
                )
                chart.update_layout(
                    template="plotly_dark",
                    paper_bgcolor="rgba(0,0,0,0)",
                    plot_bgcolor="rgba(0,0,0,0)",
                    margin=dict(l=12, r=12, t=52, b=12),
                    height=320,
                    showlegend=False,
                )
                st.plotly_chart(chart, use_container_width=True)
            with latest:
                st.markdown("##### Latest activity")
                st.dataframe(
                    history_df[["Timestamp", "Algorithm", "Operation"]].head(6),
                    hide_index=True,
                    use_container_width=True,
                )
            st.caption("Activity is stored locally. Inputs and outputs are not shown on this overview.")
        else:
            st.info("No lab activity yet. Try a cipher in the quick demo or use the workbench to begin.")

        st.markdown("#### Choose a direction")
        cards = st.columns(3)
        card_content = [
            ("01", "Encrypt & decrypt", "Try five classical ciphers with their matching key formats."),
            ("02", "Analyse ciphertext", "Explore letter patterns and estimate a Vigenère key."),
            ("03", "Review your work", "See saved operation history and download a report."),
        ]
        for column, (number, title, description) in zip(cards, card_content):
            with column:
                st.markdown(
                    '<div class="dashboard-card">'
                    '<div class="dashboard-card-number">{}</div>'
                    '<div class="dashboard-card-title">{}</div>'
                    '<div class="dashboard-card-copy">{}</div>'
                    '</div>'.format(number, title, description),
                    unsafe_allow_html=True,
                )

    with demo_tab:
        st.markdown("#### Run a small example")
        st.caption("Preview an encryption result without adding it to your saved operation history.")
        demo_cipher = st.selectbox(
            "Choose a cipher",
            ["Vigenère", "Caesar", "Rail Fence", "Playfair", "Hill"],
            key="dashboard_demo_cipher",
        )
        demo_text = st.text_area(
            "Plaintext",
            value="ATTACK AT DAWN",
            height=110,
            key="dashboard_demo_text",
        )
        if demo_cipher == "Vigenère":
            demo_key = st.text_input("Vigenère key", value="LEMON", key="dashboard_demo_vigenere_key")
        elif demo_cipher == "Caesar":
            demo_key = st.number_input("Shift (0–25)", min_value=0, max_value=25, value=3, key="dashboard_demo_caesar_shift")
        elif demo_cipher == "Rail Fence":
            demo_key = st.number_input("Number of rails", min_value=2, max_value=20, value=3, key="dashboard_demo_rails")
        elif demo_cipher == "Playfair":
            demo_key = st.text_input("Playfair keyword", value="MONARCHY", key="dashboard_demo_playfair_key")
        else:
            demo_key = st.text_input("Hill matrix (four comma-separated integers)", value="3,3,2,5", key="dashboard_demo_hill_key")

        if st.button("Generate preview", type="primary", key="dashboard_demo_run"):
            if not demo_text.strip():
                st.error("Enter some plaintext first.")
            else:
                try:
                    if demo_cipher == "Vigenère":
                        result = vig_encrypt(demo_text, demo_key)
                    elif demo_cipher == "Caesar":
                        result = caesar_encrypt(demo_text, int(demo_key))
                    elif demo_cipher == "Rail Fence":
                        result = rail_encrypt(demo_text, int(demo_key))
                    elif demo_cipher == "Playfair":
                        result = playfair_encrypt(demo_text, demo_key)
                    else:
                        matrix = [int(value.strip()) for value in demo_key.split(",")]
                        if len(matrix) != 4:
                            raise ValueError("Hill key must contain exactly four comma-separated integers.")
                        result = hill_encrypt(demo_text, matrix)
                    st.markdown("##### Ciphertext preview")
                    st.code(result, language=None)
                except ValueError as error:
                    st.error(str(error))

    with guide_tab:
        st.markdown("#### A simple path through the lab")
        guide_columns = st.columns(3)
        guide_steps = [
            ("01 · Learn", "Choose a cipher in the workbench and compare how different keys change the same text."),
            ("02 · Investigate", "Encrypt a long English passage with Vigenère, then inspect its frequency and key-length clues."),
            ("03 · Reflect", "Try automatic recovery and compare its ranked plaintexts with the original."),
        ]
        for column, (step, description) in zip(guide_columns, guide_steps):
            with column:
                st.markdown(
                    '<div class="dashboard-card">'
                    '<div class="dashboard-card-number">{}</div>'
                    '<div class="dashboard-card-copy">{}</div>'
                    '</div>'.format(step, description),
                    unsafe_allow_html=True,
                )
        st.warning("These historical ciphers are for education only and should not be used to protect real information.")

elif page == "Encryption & Decryption":
    st.subheader("Cipher workbench")
    algorithm = st.selectbox("Cipher", ["Vigenère", "Caesar", "Rail Fence", "Playfair", "Hill"])
    operation = st.radio("Operation", ["Encrypt", "Decrypt"], horizontal=True)
    text = st.text_area("Input text", height=180, placeholder="Enter plaintext or ciphertext...")
    if algorithm == "Vigenère":
        key = st.text_input("Key", value="LEMON")
    elif algorithm == "Caesar":
        key = st.number_input("Shift (0–25)", min_value=0, max_value=25, value=3)
    elif algorithm == "Rail Fence":
        key = st.number_input("Number of rails", min_value=2, max_value=20, value=3)
    elif algorithm == "Playfair":
        key = st.text_input("Key")
    elif algorithm == "Hill":
        key = st.text_input("Key")
        st.caption("Hill cipher uses a 2×2 key matrix entered as four integers, comma-separated. Example: 3,3,2,5 (determinant must be invertible mod 26).")
    if st.button("Run", type="primary"):
        try:
            if not text:
                st.error("Enter some text first.")
            elif algorithm == "Vigenère":
                result = vig_encrypt(text, key) if operation == "Encrypt" else vig_decrypt(text, key)
            elif algorithm == "Caesar":
                result = caesar_encrypt(text, int(key)) if operation == "Encrypt" else caesar_decrypt(text, int(key))
            elif algorithm == "Rail Fence":
                result = rail_encrypt(text, int(key)) if operation == "Encrypt" else rail_decrypt(text, int(key))
            elif algorithm == "Playfair":
                result = playfair_encrypt(text, key) if operation == "Encrypt" else playfair_decrypt(text, key)
            else:
                matrix = [int(x.strip()) for x in key.split(",")]
                if len(matrix) != 4:
                    raise ValueError("Hill key must contain exactly four comma-separated integers.")
                result = hill_encrypt(text, matrix) if operation == "Encrypt" else hill_decrypt(text, matrix)
            st.success("Operation completed")
            st.code(result, language=None)
            record(algorithm, operation, text, result)
            st.download_button("Download result", result, file_name="vigilant_result.txt")
        except Exception as e:
            st.error(str(e))
    if algorithm == "Vigenère":
        if st.button("Generate random Vigenère key"):
            st.code(generate_vigenere_key(12))

elif page == "Cryptanalysis":
    st.subheader("Vigenère cryptanalysis laboratory")
    st.caption("This page is designed for Vigenère ciphertext. It uses English-language patterns, so results are clues—not guaranteed answers.")
    cipher = st.text_area("Ciphertext (letters are analysed; other characters are ignored)", height=160)
    max_key_length = st.slider("Maximum key length to test", min_value=2, max_value=20, value=12)
    if st.button("Analyse ciphertext", type="primary"):
        clean = "".join(c.upper() for c in cipher if c.isalpha() and c.isascii())
        if len(clean) < 2:
            st.error("Enter at least two ASCII alphabetic characters.")
            st.session_state.pop("cryptanalysis", None)
        else:
            st.session_state["cryptanalysis"] = {
                "cipher": cipher,
                "clean": clean,
                "freqs": letter_frequencies(clean),
                "ic": index_of_coincidence(clean),
                "estimates": kasiski_key_lengths(clean),
                "friedman": estimate_key_length(clean),
            }

    analysis = st.session_state.get("cryptanalysis")
    if analysis and analysis["cipher"] != cipher:
        analysis = None
        st.info("Ciphertext changed. Analyse it again to refresh the results.")
    if analysis:
        clean = analysis["clean"]
        a, b, c = st.columns(3)
        a.metric("Letters analysed", len(clean), help="Only ASCII letters are used; spaces and punctuation are ignored.")
        b.metric("Index of Coincidence", f"{analysis['ic']:.4f}", help="English text is often near 0.067; random-looking text is often near 0.038.")
        c.metric("Friedman key-length estimate", f"{analysis['friedman']:.2f}" if analysis["friedman"] else "Unavailable")

        with st.expander("What do these results mean?"):
            st.markdown("""
            - **Letter frequency** counts each A–Z letter. A Vigenère cipher can hide normal English frequencies, but each key position still uses a Caesar shift.
            - **Index of Coincidence (IC)** compares how often letters repeat. English-like IC can suggest a short/repeating key; a lower value can suggest a longer or less English-like sample.
            - **Friedman estimate** uses the overall IC to estimate a key length. Treat it as a rough clue, especially for short messages.
            - **Kasiski examination** finds repeated ciphertext sequences and checks their distances for common factors. A candidate is not proof of the key length.
            - **Average column IC** tests possible key lengths by grouping every nth letter. Lengths with English-like columns are worth checking; multiples of the real length can also score well.
            """)

        st.markdown("#### Letter frequency")
        df = pd.DataFrame({"Letter": list(analysis["freqs"].keys()), "Count": list(analysis["freqs"].values())})
        st.plotly_chart(px.bar(df, x="Letter", y="Count", title="Ciphertext letter frequencies"), use_container_width=True)
        st.markdown("#### Key-length clues")
        candidates = set(analysis["estimates"])
        key_lengths = range(1, min(max_key_length, len(clean) // 5) + 1)
        length_rows = [
            {
                "Possible length": length,
                "Average column IC": round(average_column_ic(clean, length), 4),
                "Kasiski candidate": "Yes" if length in candidates else "",
            }
            for length in key_lengths
        ]
        if length_rows:
            length_df = pd.DataFrame(length_rows).sort_values("Average column IC", ascending=False)
            st.dataframe(length_df, hide_index=True, use_container_width=True)
        st.caption(
            "Kasiski candidates: "
            + (", ".join(str(length) for length in analysis["estimates"]) if analysis["estimates"] else "none found")
            + ". A real key length and its multiples may both appear."
        )
        st.caption("The table is a shortlist, not a definite answer. English text and longer ciphertext usually give better clues.")
        if st.button("Attempt automatic Vigenère key recovery"):
            candidates = recover_vigenere(cipher, max_key_length=max_key_length, top_n=5)
            if not candidates:
                st.warning("No candidate generated. Recovery needs at least 40 letters; several hundred English letters work much better.")
            else:
                st.markdown("#### Ranked candidates")
                for i, item in enumerate(candidates, 1):
                    st.write(
                        f"**{i}. Key:** `{item['key']}` "
                        f"({item['key_length']} letters) — English-pattern score: `{item['score']:.2f}`"
                    )
                    st.code(item["plaintext"][:1200], language=None)
                st.caption("Scores rank candidates by common English letter patterns; they are not probabilities. Check whether the plaintext makes sense.")
                record("Vigenère", "Cryptanalysis", analysis["cipher"], str(candidates[0]))

elif page == "Cipher Comparison":
    st.subheader("Classical cipher comparison")
    sample = st.text_area("Sample plaintext", "ATTACK AT DAWN", height=100)
    key = st.text_input("Vigenère key", "LEMON")
    shift = st.slider("Caesar shift", 1, 25, 3)
    if st.button("Compare outputs"):
        rows = [
            {"Cipher": "Vigenère", "Output": vig_encrypt(sample, key)},
            {"Cipher": "Caesar", "Output": caesar_encrypt(sample, shift)},
            {"Cipher": "Rail Fence", "Output": rail_encrypt(sample, 3)},
        ]
        st.dataframe(pd.DataFrame(rows), use_container_width=True)
        st.info("Playfair and Hill require their own key formats and are available in the workbench. This comparison illustrates output behaviour, not modern security strength.")

elif page == "History & Reports":
    st.subheader("Operation history")
    history = get_history()
    if history:
        df = pd.DataFrame(history, columns=["ID", "Timestamp", "Algorithm", "Operation", "Input preview", "Output preview"])
        st.dataframe(df, use_container_width=True)
        report = make_report(history)
        st.download_button("Download history report", report, file_name="vigilant_history_report.txt")
    else:
        st.info("No operations recorded yet.")

else:
    st.subheader("About VIGILANT")
    st.markdown("""
    **VIGILANT** is a Python-based educational platform for classical cryptography and cryptanalysis.

    **Implemented concepts**
    - Monoalphabetic substitution: Caesar.
    - Polyalphabetic substitution: Vigenère.
    - Digraph substitution: Playfair.
    - Polygraphic substitution: Hill (2×2).
    - Transposition: Rail Fence.
    - Statistical cryptanalysis: frequency analysis, Index of Coincidence, Kasiski examination, Friedman estimate and heuristic key recovery.

    **Security note:** these historical algorithms are intentionally included for learning. For real applications, use a vetted authenticated-encryption library and established key-management practices; do not design a new production cipher.
    """)
