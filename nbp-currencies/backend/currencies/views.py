from datetime import date
from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response

from .models import Currency, ExchangeRate
from .serializers import CurrencySerializer, ExchangeRateSerializer
from .nbp_client import NBPClient


@api_view(['GET'])
def lista_walut(request):
    waluty = Currency.objects.all()
    serializer = CurrencySerializer(waluty, many=True)
    return Response(serializer.data)


@api_view(['GET'])
def kursy_dla_daty(request, data):
    try:
        data_obj = date.fromisoformat(data)
    except ValueError:
        return Response(
            {'blad': 'Nieprawidłowy format daty. Użyj YYYY-MM-DD.'},
            status=status.HTTP_400_BAD_REQUEST
        )

    kursy = ExchangeRate.objects.filter(data=data_obj).select_related('waluta')

    kod_waluty = request.query_params.get('waluta')
    if kod_waluty:
        kursy = kursy.filter(waluta__kod=kod_waluty.upper())

    serializer = ExchangeRateSerializer(kursy, many=True)
    return Response({
        'data': data,
        'liczba_wynikow': kursy.count(),
        'kursy': serializer.data
    })


@api_view(['GET'])
def kursy_dla_zakresu(request):
    data_od_str = request.query_params.get('data_od')
    data_do_str = request.query_params.get('data_do')
    grupuj = request.query_params.get('grupuj', 'dzien')
    kod_waluty = request.query_params.get('waluta')

    if not data_od_str or not data_do_str:
        return Response(
            {'blad': 'Parametry data_od i data_do są wymagane.'},
            status=status.HTTP_400_BAD_REQUEST
        )

    try:
        data_od = date.fromisoformat(data_od_str)
        data_do = date.fromisoformat(data_do_str)
    except ValueError:
        return Response(
            {'blad': 'Nieprawidłowy format daty. Użyj YYYY-MM-DD.'},
            status=status.HTTP_400_BAD_REQUEST
        )

    if data_od > data_do:
        return Response(
            {'blad': 'data_od nie może być późniejsza niż data_do.'},
            status=status.HTTP_400_BAD_REQUEST
        )

    kursy = ExchangeRate.objects.filter(
        data__gte=data_od, data__lte=data_do
    ).select_related('waluta').order_by('data', 'waluta__kod')

    if kod_waluty:
        kursy = kursy.filter(waluta__kod=kod_waluty.upper())

    wynik = _grupuj_kursy(list(kursy), grupuj)

    return Response({
        'data_od': data_od_str,
        'data_do': data_do_str,
        'grupowanie': grupuj,
        'dane': wynik
    })


def _grupuj_kursy(kursy: list, grupuj: str) -> list:
    grupy = {}

    for kurs in kursy:
        if grupuj == 'rok':
            klucz = kurs.data.year
        elif grupuj == 'kwartal':
            klucz = f'{kurs.data.year}-Q{kurs.kwartal}'
        elif grupuj == 'miesiac':
            klucz = f'{kurs.data.year}-{kurs.data.month:02d}'
        else:
            klucz = str(kurs.data)

        if klucz not in grupy:
            grupy[klucz] = []
        grupy[klucz].append(ExchangeRateSerializer(kurs).data)

    return [{'okres': k, 'kursy': v} for k, v in sorted(grupy.items())]


@api_view(['POST'])
def pobierz_z_nbp(request):
    data_od_str = request.data.get('data_od')
    data_do_str = request.data.get('data_do')
    tabela = request.data.get('tabela', 'A').upper()

    if not data_od_str or not data_do_str:
        return Response(
            {'blad': 'Pola data_od i data_do są wymagane.'},
            status=status.HTTP_400_BAD_REQUEST
        )

    if tabela not in ['A', 'B']:
        return Response(
            {'blad': 'Tabela musi mieć wartość A lub B.'},
            status=status.HTTP_400_BAD_REQUEST
        )

    try:
        date.fromisoformat(data_od_str)
        date.fromisoformat(data_do_str)
    except ValueError:
        return Response(
            {'blad': 'Nieprawidłowy format daty. Użyj YYYY-MM-DD.'},
            status=status.HTTP_400_BAD_REQUEST
        )

    klient = NBPClient()
    try:
        tabele = klient.pobierz_tabele_dla_zakresu(data_od_str, data_do_str, tabela)
    except ConnectionError as e:
        return Response({'blad': str(e)}, status=status.HTTP_503_SERVICE_UNAVAILABLE)

    if not tabele:
        return Response(
            {'komunikat': 'Brak danych NBP dla podanego zakresu dat.'},
            status=status.HTTP_404_NOT_FOUND
        )

    zapisane = 0
    pomiete = 0

    for tabela_nbp in tabele:
        data_tabeli = tabela_nbp.get('effectiveDate')
        numer_tabeli = tabela_nbp.get('no', '')

        for kurs in tabela_nbp.get('rates', []):
            kod = kurs.get('code', '').upper()
            nazwa = kurs.get('currency', '')
            kurs_mid = kurs.get('mid')

            if not kod or kurs_mid is None:
                continue

            waluta, _ = Currency.objects.get_or_create(
                kod=kod,
                defaults={'nazwa': nazwa}
            )

            _, utworzono = ExchangeRate.objects.get_or_create(
                waluta=waluta,
                data=data_tabeli,
                tabela=numer_tabeli,
                defaults={'kurs_sredni': kurs_mid}
            )

            if utworzono:
                zapisane += 1
            else:
                pomiete += 1

    return Response({
        'komunikat': 'Dane zostały pobrane z API NBP.',
        'zapisane_rekordy': zapisane,
        'pominiete_duplikaty': pomiete,
        'zakres': f'{data_od_str} – {data_do_str}'
    }, status=status.HTTP_201_CREATED)


@api_view(['GET'])
def statystyki(request):
    from django.db.models import Min, Max, Count
    stats = ExchangeRate.objects.aggregate(
        pierwsza_data=Min('data'),
        ostatnia_data=Max('data'),
        liczba_rekordow=Count('id')
    )
    liczba_walut = Currency.objects.count()

    return Response({
        'liczba_walut': liczba_walut,
        'liczba_kursow': stats['liczba_rekordow'],
        'pierwsza_data': stats['pierwsza_data'],
        'ostatnia_data': stats['ostatnia_data'],
    })
