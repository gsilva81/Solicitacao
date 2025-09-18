from fastapi import FastAPI
import urllib3
import requests

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

app = FastAPI()

# Configurações SAP
BASE_URL = "https://colossus:50000/b1s/v2"
LOGIN_URL = f"{BASE_URL}/Login"

SAP_USER = "TI"
SAP_PASS = "325678"
SAP_COMPANY = "DEVSBOINDUSTRIA"

session = requests.Session()

def sap_login():
    payload = {
        "UserName": SAP_USER,
        "Password": SAP_PASS,
        "CompanyDB": SAP_COMPANY
    }
    resp = session.post(LOGIN_URL, json=payload, verify=False)
    resp.raise_for_status()
    return resp.json()

@app.get("/items")
def get_items():
    try:
        # Login no SAP
        login_data = sap_login()
        session_id = login_data.get("SessionId")
        route_id = login_data.get("RouteId")

        headers = {
            "Content-Type": "application/json",
            "Cookie": f"B1SESSION={session_id}; ROUTEID={route_id}"
        }

        # Filtros corretos
        url = (
            f"{BASE_URL}/Items?"
            "$select=ItemCode,ItemName,DefaultWarehouse,QuantityOnStock"
            "&$filter=DefaultWarehouse eq '08' and QuantityOnStock gt 0"
        )

        resp = session.get(url, headers=headers, verify=False)
        print("URL:", url)
        print("Status:", resp.status_code)
        print("Resposta:", resp.text[:500])  # só primeiros 500 chars

        resp.raise_for_status()
        data = resp.json()

        return data.get("value", [])

    except Exception as e:
        return {"error": str(e)}