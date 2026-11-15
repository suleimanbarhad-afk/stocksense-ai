"""LSTM regressor for return prediction with MC-Dropout uncertainty."""
import logging
from pathlib import Path

import numpy as np
import pandas as pd

from app.domain.models.deep.base import BaseDeepModel
from app.domain.models.deep.sequence import build_sequences

logger = logging.getLogger("app")


class LSTMModel(BaseDeepModel):
    name = "lstm"

    def __init__(
        self,
        lookback: int = 20,
        hidden_units: int = 32,
        dropout: float = 0.2,
        epochs: int = 30,
        batch_size: int = 32,
        learning_rate: float = 0.001,
        random_state: int = 42,
    ):
        self.lookback = lookback
        self.hidden_units = hidden_units
        self.dropout = dropout
        self.epochs = epochs
        self.batch_size = batch_size
        self.learning_rate = learning_rate
        self.random_state = random_state
        self.model = None
        self.feature_columns: list[str] = []
        self.n_features: int = 0

    def _build(self) -> None:
        import tensorflow as tf
        from tensorflow import keras
        from tensorflow.keras import layers

        tf.keras.utils.set_random_seed(self.random_state)

        inputs = keras.Input(shape=(self.lookback, self.n_features))
        x = layers.LSTM(
            self.hidden_units, dropout=self.dropout, recurrent_dropout=0.0
        )(inputs)
        x = layers.Dense(16, activation="relu")(x)
        outputs = layers.Dense(1)(x)
        self.model = keras.Model(inputs, outputs)
        self.model.compile(
            optimizer=keras.optimizers.Adam(learning_rate=self.learning_rate),
            loss="mse",
            metrics=["mae"],
        )

    def fit(self, X_train, y_train, X_val=None, y_val=None):
        self.feature_columns = list(X_train.columns)
        self.n_features = len(self.feature_columns)
        self._build()

        seqs, targets, _ = build_sequences(X_train, y_train, self.lookback)

        callbacks = []
        validation_data = None
        if X_val is not None and y_val is not None:
            v_seqs, v_targets, _ = build_sequences(X_val, y_val, self.lookback)
            validation_data = (v_seqs, v_targets)
            import tensorflow as tf
            callbacks.append(
                tf.keras.callbacks.EarlyStopping(
                    monitor="val_loss", patience=5, restore_best_weights=True
                )
            )

        history = self.model.fit(
            seqs, targets,
            epochs=self.epochs,
            batch_size=self.batch_size,
            validation_data=validation_data,
            callbacks=callbacks,
            verbose=0,
        )
        logger.info(
            "lstm_trained",
            extra={
                "epochs_run": len(history.history["loss"]),
                "final_loss": float(history.history["loss"][-1]),
            },
        )

    def predict(self, X: pd.DataFrame) -> np.ndarray:
        # For prediction: we need at least `lookback` rows. Return NaN-padded array
        # aligned to X.index so the caller can drop the warmup.
        if len(X) < self.lookback:
            return np.full(len(X), np.nan)

        seqs, _, timestamps = build_sequences(
            X[self.feature_columns],
            pd.Series(np.zeros(len(X)), index=X.index),
            self.lookback,
        )
        preds = self.model.predict(seqs, verbose=0).flatten()

        # Re-align to X.index (first lookback-1 rows are NaN)
        out = np.full(len(X), np.nan, dtype=np.float32)
        offset = len(X) - len(preds)
        out[offset:] = preds
        return out

    def predict_with_uncertainty(
        self, X: pd.DataFrame, n_samples: int = 30
    ) -> tuple[np.ndarray, np.ndarray]:
        """MC-Dropout: N stochastic forward passes."""
        import tensorflow as tf

        if len(X) < self.lookback:
            empty = np.full(len(X), np.nan)
            return empty, empty

        seqs, _, _ = build_sequences(
            X[self.feature_columns],
            pd.Series(np.zeros(len(X)), index=X.index),
            self.lookback,
        )

        all_preds = []
        for _ in range(n_samples):
            # training=True enables dropout at inference time
            preds = self.model(seqs, training=True).numpy().flatten()
            all_preds.append(preds)
        stacked = np.stack(all_preds, axis=0)
        mean = stacked.mean(axis=0)
        std = stacked.std(axis=0)

        out_mean = np.full(len(X), np.nan, dtype=np.float32)
        out_std = np.full(len(X), np.nan, dtype=np.float32)
        offset = len(X) - len(mean)
        out_mean[offset:] = mean
        out_std[offset:] = std
        return out_mean, out_std

    def save(self, path: Path) -> None:
        keras_path = str(path).replace(".joblib", ".keras")
        self.model.save(keras_path)
        import json
        meta = {
            "feature_columns": self.feature_columns,
            "lookback": self.lookback,
            "hidden_units": self.hidden_units,
            "dropout": self.dropout,
            "name": self.name,
        }
        with open(str(path).replace(".joblib", ".json"), "w") as f:
            json.dump(meta, f)

    @classmethod
    def load(cls, path: Path) -> "LSTMModel":
        import json
        import tensorflow as tf  # noqa: F401
        from tensorflow import keras

        meta_path = str(path).replace(".joblib", ".json")
        with open(meta_path) as f:
            meta = json.load(f)
        obj = cls(
            lookback=meta["lookback"],
            hidden_units=meta["hidden_units"],
            dropout=meta["dropout"],
        )
        obj.feature_columns = meta["feature_columns"]
        obj.n_features = len(obj.feature_columns)
        obj.model = keras.models.load_model(str(path).replace(".joblib", ".keras"))
        return obj