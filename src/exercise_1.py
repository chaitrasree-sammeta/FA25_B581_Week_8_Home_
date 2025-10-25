import requests
import json
BASE_URL = "http://159.203.105.138:8080/fhir/"
HEADERS = {"Accept": "application/fhir+json", "Content-Type": "application/fhir+json"}


# 1) Search for a Condition by ID
def get_condition_by_id(base_url, condition_id):
    url = f"{base_url}Condition/{condition_id}"
    response = requests.get(url, headers=HEADERS)
    return response


# 2) POST a new Practitioner
def create_practitioner(base_url, practitioner_json):
    url = f"{base_url}Practitioner"
    response = requests.post(url, headers=HEADERS, json=practitioner_json)
    return response


# 3) Search Practitioners by _lastUpdated > given date
def search_practitioners_last_updated(base_url, date_iso):
    url = f"{base_url}Practitioner"
    params = {"_lastUpdated": f"gt{date_iso}"}
    response = requests.get(url, headers=HEADERS, params=params)
    return response


# 4) Search all female Patients within a birthdate range
def search_female_patients_by_birthdate(base_url, start_date, end_date):
    url = f"{base_url}Patient"
    params = {"gender": "female", "birthdate": f"ge{start_date}", "birthdate": f"le{end_date}"}
    response = requests.get(url, headers=HEADERS, params=params)
    return response


# 5) Use _sort to search for Practitioners
def search_practitioners_sorted(base_url, sort_field):
    url = f"{base_url}Practitioner"
    params = {"_sort": sort_field}
    response = requests.get(url, headers=HEADERS, params=params)
    return response


# 6) Use _count to fetch only five male Patients
def get_five_male_patients(base_url):
    url = f"{base_url}Patient"
    params = {"gender": "male", "_count": "5"}
    response = requests.get(url, headers=HEADERS, params=params)
    return response


# MAIN PROGRAM
if __name__ == "__main__":
    # 1) Condition by ID
    print("Search Condition by ID")
    r = get_condition_by_id(BASE_URL, "97")
    print(r.status_code)
    print(r.text)

    # 2) Create Practitioner
    print("Create Practitioner from JSON file")
    with open("data/practitioner.json", "r") as file:
        practitioner_data = json.load(file)
    r = create_practitioner(BASE_URL, practitioner_data)
    print("Status:", r.status_code)
    print(r.text)

    # 3) Practitioners updated after a date
    print("Search Practitioners updated after 2024-01-01")
    r = search_practitioners_last_updated(BASE_URL, "2024-01-01")
    print(r.status_code)
    print(r.text)

    # 4) Female patients within birthdate range
    print("Search female patients born 1990-2000")
    r = search_female_patients_by_birthdate(BASE_URL, "1990-01-01", "2000-12-31")
    print(r.status_code)
    print(r.text)

    # 5) Sort Practitioners
    print("Search Practitioners sorted by name")
    r = search_practitioners_sorted(BASE_URL, "name")
    print(r.status_code)
    print(r.text)

    # 6) Five male Patients only
    print("Fetch five male patients")
    r = get_five_male_patients(BASE_URL)
    print(r.status_code)
    print(r.text)