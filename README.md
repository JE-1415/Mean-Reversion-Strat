# Mean Reversion Strategy
Simple mean reversion strategy for OANDA using bollinger bands calculated with 5 minute candles.

Simple moving average(SMA) = the mean of the last 20 candles mid price

Standard deviation(SD) = the standard deviation of the last 20 candles

Upper band = SMA + 2*(SD)

Lower Band  = SMA - 2*(SD)

Buy when below lower band, short when above and closes at SMA


I back-tested using the last 60 days of 5 minute candles on the SPX. This led to a result over that period of roughly -4%. The back-test assumed only 1 position was active, the account starting value was 5000, there was no overnight fees, the order size was 20% of the account value.

<img width="995" height="505" alt="b3770cb8-6eae-409b-90bf-b44b233ce805" src="https://github.com/user-attachments/assets/87295b01-eccb-4279-ae9f-b151bbdc4c7f" />
