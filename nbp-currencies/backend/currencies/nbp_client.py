import requests
from typing import List, Dict, Optional


NBP_API_BASE = 'https://api.nbp.pl/api'


class NBPClient:

    def pobierz_tabele_dla_daty(self, data: str, tabela: str = 'A') -> Optional[Dict]:
        url = f'{NBP_API_BASE}/exchangerates/tables/{tabela}/{data}/'
        try:
            response = requests.get(url, params={'format': 'json'}, timeout=10)
            if response.status_code == 200:
                return response.json()[0]
            elif response.status_code == 404:
                return None
            else:
                response.raise_for_status()
        except requests.RequestException as e:
            raise ConnectionError(f'Błąd połączenia z API NBP: {e}')

    def pobierz_tabele_dla_zakresu(
        self, data_od: str, data_do: str, tabela: str = 'A'
    ) -> List[Dict]:
        url = f'{NBP_API_BASE}/exchangerates/tables/{tabela}/{data_od}/{data_do}/'
        try:
            response = requests.get(url, params={'format': 'json'}, timeout=30)
            if response.status_code == 200:
                return response.json()
            elif response.status_code == 404:
                return []
            else:
                response.raise_for_status()
        except requests.RequestException as e:
            raise ConnectionError(f'Błąd połączenia z API NBP: {e}')

    def pobierz_dostepne_waluty(self, tabela: str = 'A') -> List[Dict]:
        url = f'{NBP_API_BASE}/exchangerates/tables/{tabela}/today/'
        try:
            response = requests.get(url, params={'format': 'json'}, timeout=10)
            if response.status_code == 200:
                tabela_data = response.json()[0]
                return tabela_data.get('rates', [])
            url_last = f'{NBP_API_BASE}/exchangerates/tables/{tabela}/last/1/'
            response = requests.get(url_last, params={'format': 'json'}, timeout=10)
            response.raise_for_status()
            return response.json()[0].get('rates', [])
        except requests.RequestException as e:
            raise ConnectionError(f'Błąd połączenia z API NBP: {e}')
