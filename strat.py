import conf
import requests
from oandapyV20 import API
import oandapyV20.endpoints.instruments as instruments
import oandapyV20.endpoints.accounts as accounts
import oandapyV20.endpoints.orders as orders
import oandapyV20.endpoints.positions as positions
import pandas as pd
import time

#Vars
instrument = "SPX500_USD"
client = API(access_token=conf.OANDA_API_KEY)
last_candle_time = None

def fetch():

    params = {
        "count" : 30,
        "granularity" : "M5",
        "Price" : "M"
    }

    b = instruments.InstrumentsCandles(instrument=instrument, params=params)
    client.request(b)
    candles = b.response['candles']
    dates = []
    closes = []
    complete = []

    for i in range(len(candles) - 1):
        date = candles[i]['time']
        dates.append(date)
        close = float(candles[i]['mid']['c'])
        closes.append(close)
        value = candles[i]['complete']
        complete.append(value)

    data = {
        "Dates" : dates,
        "Mid" : closes,
        "Complete" : complete
    }


    dt = pd.DataFrame(data)
    dt['Dates'] = pd.to_datetime(dt['Dates'])



    dt['SMA'] = dt['Mid'].rolling(window=20).mean()
    dt['sd'] = dt['Mid'].rolling(window=20).std()
    Uband = []
    Lband = []


    for i in range(len(dt)):
        x = dt['sd'][i]
        y = dt['SMA'][i]
        if pd.notna(x) and pd.notna(y):
            Uband.append(y + x*2)
            Lband.append(y - x*2)
        else:
            Uband.append(float("nan"))
            Lband.append(float("nan"))

    dt['U-Band'] = Uband
    dt['L-Band'] = Lband


    return dt


def place_order(units):
    data = {
        "order" : {
            'instrument' : instrument,
            'units' : units,
            'type'  : "MARKET",
        }
    }
    r = orders.OrderCreate(conf.OANDA_ACCOUNT_ID, data=data)
    client.request(r)
    print(f"Placed order for {instrument}")


def signals(dt):
    num = len(dt)-1
    if float(dt['Mid'][num]) < float(dt['L-Band'][num]):
        print("Buy Signal - Under Lower Band")
        place_order(0.01)
    elif float(dt['Mid'][num]) > float(dt['U-Band'][num]):
        print("Sell Signal - Above Upper band")
        place_order(-0.01)
    else:
        print("No signal")


def close(dt):
    num = len(dt) - 1
    r = positions.PositionDetails(accountID=conf.OANDA_ACCOUNT_ID, instrument=instrument)
    client.request(r)
    x = r.response
    l = float(x['position']['long']['units'])
    s = float(x['position']['short']['units'])
    if l == 0 and s == 0:
        print("No positions active")

    if l > 0:
        if dt['Mid'][num] >= dt['SMA'][num]:
           data = {
               'longUnits' : 'ALL'
           }
           r = positions.PositionClose(accountID=conf.OANDA_ACCOUNT_ID, instrument=instrument, data=data)
           client.request(r)
           print(r.response)
        else:
            print("No close signal")
    if s < 0:
        if dt['Mid'][num] <= dt['SMA'][num]:
           data = {
               'shortUnits' : 'ALL'
           }
           r = positions.PositionClose(accountID=conf.OANDA_ACCOUNT_ID, instrument=instrument, data=data)
           client.request(r)
           print(r.response)
        else:
            print("No close signal")

def mean_recur():
    global last_candle_time
    while True:
        try:
            dt = fetch()
            candle_time = dt['Dates'][len(dt) - 1]

            if candle_time != last_candle_time:
                signals(dt)
                close(dt)
                last_candle_time = candle_time
            else:
                print("No new candle Yet")
        except Exception as e:
                print("Error:", e)
        time.sleep(2)
            

