import json
import urllib.error
import urllib.request

import streamlit as st

API_URL = "http://127.0.0.1:8000/api/products"


def api_request(method: str, path: str = "", payload: dict | None = None):
    data = None
    headers = {}
    if payload is not None:
        data = json.dumps(payload).encode("utf-8")
        headers["Content-Type"] = "application/json"
    request = urllib.request.Request(
        f"{API_URL}{path}",
        data=data,
        headers=headers,
        method=method,
    )
    try:
        with urllib.request.urlopen(request) as response:
            if response.status == 204:
                return None
            return json.load(response)
    except urllib.error.HTTPError as error:
        detail = error.read().decode("utf-8")
        raise RuntimeError(detail) from error


st.set_page_config(page_title="Склад", page_icon="📦")
st.title("Учёт товаров на складе")

with st.form("new_product"):
    st.subheader("Новый товар")
    name = st.text_input("Название")
    sku = st.text_input("Артикул")
    quantity = st.number_input("Количество", min_value=0, step=1)
    unit = st.text_input("Единица измерения", value="шт")
    submitted = st.form_submit_button("Добавить")

if submitted:
    if not name or not sku:
        st.warning("Укажите название и артикул.")
    else:
        try:
            api_request(
                "POST",
                "/",
                {"name": name, "sku": sku, "quantity": int(quantity), "unit": unit},
            )
            st.success("Товар добавлен.")
        except RuntimeError as error:
            st.error(str(error))

st.subheader("Остатки")
try:
    products = api_request("GET", "/")
except RuntimeError as error:
    st.error(f"API недоступен. Запустите сервер и обновите страницу. {error}")
    products = []

if products:
    st.dataframe(products, use_container_width=True)
else:
    st.info("На складе пока нет товаров.")
