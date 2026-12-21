from datetime import datetime
import yfinance as yf
import matplotlib.pyplot as plt
import pandas as pd
 
starting_balance = 5000
ma = 20
risk = 0.2

#5Minute data
start = datetime(2026, 10, 23)
end = datetime(2026, 12, 20)
ticker = "SPY"
interval = "5m"

price = yf.download(tickers=ticker, start=start, interval=interval, end=end, multi_level_index=False)

price = pd.DataFrame(price)

price.drop(['Volume', 'High', 'Low'], inplace=True, axis=1)

price['SMA'] = price['Close'].rolling(window=ma).mean()
price['SD'] = price['Close'].rolling(window=ma).std()

Uband = []
Lband = []

for i in range(len(price)):
    x = price['SD'].iloc[i]
    y = price['SMA'].iloc[i]
    if pd.notna(x) and pd.notna(y):
        Uband.append(y + x*2)
        Lband.append(y - x*2)
    else:
        Uband.append(float("nan"))
        Lband.append(float("nan"))

price['U-Band'] = Uband
price['L-Band'] = Lband


price['Buy'] = price['Close'] <= price['L-Band']
price['Sell'] = price['Close'] >= price['U-Band']

account = [starting_balance]
opened = 0
closed = 0
no_signal = 0
position = False
Long = False
Short = False

for i in range(len(price)-1):
    if position == False:
        if price['Buy'].iloc[i] == True:
            buy_p = price['Open'].iloc[i+1]
            units = float(account[-1]) * risk/buy_p
            commision = (buy_p * units) * 0.0015
            position = True
            Long = True
            account.append(float(account[-1]))   
            opened += 1             

        elif price['Sell'].iloc[i] == True:
            short_p = price['Open'].iloc[i+1]
            units = float(account[-1]) * risk/buy_p
            commision = (short_p * units) * 0.0015
            position = True
            Short = True
            account.append(float(account[-1]))
            opened += 1            
        else:
            
            account.append(account[-1])
            no_signal +=1               
    elif position == True:
        if Long == True and price['Close'].iloc[i] >= price['SMA'].iloc[i]:
            buy_c = price['Open'].iloc[i+1]
            diff = (buy_c - buy_p) * units
            current = account[-1]
            account.append(current + diff - commision)
            closed += 1           
            position = False
            Long = False
            units = 0
        elif Short == True and price['Close'].iloc[i] <= price['SMA'].iloc[i]:
            short_c = price['Open'].iloc[i+1]
            diff = (short_p - short_c) * units
            current = account[-1]
            account.append(current + diff - commision)
            closed += 1
            position = False
            Short = False
            units = 0
        else:
            account.append(account[-1])
            no_signal +=1                 



if position == False:
    pass
else:
    if Long == True:
        buy_c = price['Open'].iloc[-1]
        diff = (buy_c - buy_p)
        current = account[-1]
        account.append(current + diff)
        closed += 1           
        position = False
        Long = False       
    elif Short:
        short_c = price['Open'].iloc[i+1]
        diff = (short_p - short_c)
        current = account[-1]
        account.append(current + diff)
        closed += 1
        position = False
        Short = False


print(len(account))
print(len(price))
price['account'] = account
x = price['account'].iloc[-1]
print(x)

print(price['Buy'].sum(), price['Sell'].sum())
print(f"Opened = {opened}, closed = {closed}, no signal = {no_signal}")
price['account']
plt.figure(figsize=(12,6))

plt.plot(price['account'])
plt.show()
