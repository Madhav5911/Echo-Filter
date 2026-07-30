# python -m venv venv
# venv\scripts\activate
# pip install streamlit
# streamlit run filename.py

import streamlit as st

st.title("my first streamlit app")
st.write("hello vishal")
st.success("welcome vishal")
st.balloons()

st.header("header")
st.subheader("sub header")
st.text("anythonhg")


st.markdown("# heading")
st.markdown("## heading2")
st.markdown("**heading3**")
st.markdown("*heading3*")


code ='''
print("hello")

'''
st.code(code)

# textbox
name=st.text_input("enter name")
st.write(name)

age=st.number_input("enter age")
st.write(age)

about=st.text_area("about yourself")
st.write(about)


paswword=st.text_input("password",type="password")

date=st.date_input("select date")

time=st.time_input("time")
if st.button("click me"):
    st.success("butn pressed")


agree=st.checkbox("i agree")
if agree:
    st.write("accpted")

gender=st.radio(
        "selected gender",
        ["male","female"]
    )
st.write(gender)


course=st.selectbox(
    "choose course",
    ["py","ai","ml","java"]
)
st.write(course)

age=st.slider("age",1,100)
st.write(age)

st.image("pexels-codioful-6985129.jpg")
# st.video("")
# st.audio()
file=st.file_uploader("upload csv")
if file:
    st.success("uploaded")


import pandas as pd
df=pd.read_csv("student.csv")
st.dataframe(df)
st.table(df)



st.line_chart(df)

st.bar_chart(df)
st.area_chart(df)

st.sidebar.title("menu")
st.title("main page")