import streamlit as st
from classifier import score

st.title("SMS spam classifier")
st.caption("For short English messages. Use examples without personal details.")
message = st.text_area("Message", max_chars=4000)
if st.button("Classify"):
    value = score(message)
    if value is None:
        st.warning("Enter a message with more recognizable English words.")
    else:
        st.subheader("Likely spam" if value >= .5 else "Likely regular message")
        st.write(f"Spam model score {value:.1%}")
        st.caption("The model can make mistakes, especially on new scams and longer emails.")
