import numpy as np
import execution as ex

def test_schedules_fill_whole_order():
    for s in (ex.twap(10, 60), ex.vwap(10, np.arange(1, 61)), ex.immediate(10, 60)):
        assert np.isclose(s.sum(), 10)

def test_buy_pays_more_sell_receives_less():
    price, vol, s = np.array([100., 101., 100.]), np.full(3, 50.), ex.twap(3, 3)
    assert (ex.fill_prices(s, price, vol, 1) > price).all()
    assert (ex.fill_prices(s, price, vol, -1) < price).all()

def test_slippage_sign():
    assert ex.slippage_bps(101, 100, 1) > 0
    assert ex.slippage_bps(101, 100, -1) < 0
