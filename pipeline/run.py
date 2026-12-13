from forecast.curve import Curve
from forecast.data import DataReader
from forecast.model import SentinelCurve
from forecast.config import Config

if __name__ == "__main__":
    config = Config()
    reader = DataReader(config.data)
    model  = SentinelCurve()

    curve = Curve(config, reader, model)
    curve.train()
    curve.save(curve.predict())