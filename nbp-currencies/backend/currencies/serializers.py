from rest_framework import serializers
from .models import Currency, ExchangeRate


class CurrencySerializer(serializers.ModelSerializer):
    class Meta:
        model = Currency
        fields = ['id', 'kod', 'nazwa']


class ExchangeRateSerializer(serializers.ModelSerializer):
    kod_waluty = serializers.CharField(source='waluta.kod', read_only=True)
    nazwa_waluty = serializers.CharField(source='waluta.nazwa', read_only=True)
    rok = serializers.IntegerField(read_only=True)
    kwartal = serializers.IntegerField(read_only=True)
    miesiac = serializers.IntegerField(read_only=True)

    class Meta:
        model = ExchangeRate
        fields = [
            'id', 'kod_waluty', 'nazwa_waluty',
            'data', 'kurs_sredni', 'tabela',
            'rok', 'kwartal', 'miesiac'
        ]


class ExchangeRateGroupedSerializer(serializers.Serializer):
    rok = serializers.IntegerField(required=False)
    kwartal = serializers.IntegerField(required=False)
    miesiac = serializers.IntegerField(required=False)
    data = serializers.DateField(required=False)
    kursy = ExchangeRateSerializer(many=True, read_only=True)
