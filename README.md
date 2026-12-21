# Mean Reversion Strategy
Simple mean reversion strategy for OANDA using bollinger bands calculated with 5 minute candles.

Simple moving average(SMA) = the mean of the last 20 candles mid price

Standard deviation(SD) = the standard deviation of the last 20 candles

Upper band = SMA + 2*(SD)

Lower Band  = SMA - 2*(SD)

Buy when below lower band, short when above and closes at SMA
