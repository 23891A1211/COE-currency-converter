import streamlit as st
import requests
import pycountry

def get_countries_with_currency():
    countries = {}
    for country in pycountry.countries:
        try:
            currency = pycountry.currencies.get(numeric=country.numeric)
            if currency:
                countries[country.name] = currency.alpha_3
        except:
            continue
    countries["India"] = "INR"
    countries["United States"] = "USD"
    countries["United Kingdom"] = "GBP"
    countries["European Union"] = "EUR"
    return countries

def convert_currency(amount, from_currency, to_currency):
    # ExchangeRate-API: https://open.er-api.com/v6/latest/
    url = f"https://open.er-api.com/v6/latest/{from_currency}"
    try:
        resp = requests.get(url, timeout=10)
        if resp.status_code != 200:
            return None, None
        response = resp.json()
        rates = response.get("rates", {})
        if to_currency in rates:
            rate = rates[to_currency]
            converted = float(amount) * rate
            return converted, rate
        else:
            return None, None
    except Exception as e:
        return None, None

st.set_page_config(page_title="Currency Converter", page_icon="", layout="centered")


st.markdown("<div class='title-text'>Currency Converter</div>", unsafe_allow_html=True)
st.markdown("<div class='desc-text'>Convert from one country’s currency to another usinglive exchange rates</div>", unsafe_allow_html=True)

st.sidebar.title("About")
st.sidebar.info("This app converts currencies using live rates from <b>Frankfurter API</b>.\nSelect your countries and amount, then click convert.")

countries = get_countries_with_currency()
country_list = sorted(countries.keys())

amount = st.number_input(" Enter amount:", min_value=0.0, step=1.0)

from_country = st.radio(
    "From Country:",
    country_list,
    index=country_list.index("India"),
    horizontal=True if len(country_list) <= 6 else False
)
to_country = st.radio(
    "To Country:",
    country_list,
    index=country_list.index("United States"),
    horizontal=True if len(country_list) <= 6 else False
)

if st.button("Convert"):
    from_currency = countries[from_country]
    to_currency = countries[to_country]

    converted_value, rate = convert_currency(amount, from_currency, to_currency)

    if converted_value is not None and rate is not None:
        st.success(f"{amount} {from_currency} = {converted_value:.2f} {to_currency}")
        st.info(f"Real-time rate: 1 {from_currency} = {rate:.4f} {to_currency}")
    else:
        st.error("Conversion failed. The currency API may be down, unreachable, or rate-limited. Please check your internet connection or try again later.")
