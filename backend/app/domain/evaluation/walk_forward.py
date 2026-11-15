"""Walk-forward validation: N rolling folds, strictly out-of-sample."""
import logging
from dataclasses import dataclass, field

import numpy as np
import pandas as pd

from app.core.exceptions import InsufficientDataError

logger = logging.getLogger("app")


@dataclass
class FoldResult:
    fold: int
    train_rows: int
    test_rows: int
    train_start: str
    train_end: str
    test_start: str
    test_end: str
    rmse: float
    mae: float
    r2: float
    directional_accuracy: float


@dataclass
class WalkForwardReport:
    model_type: str
    symbol: str
    horizon: int
    n_folds: int
    folds: list[FoldResult] = field(default_factory=list)
    # Aggregate statistics
    rmse_mean: float = 0.0
    rmse_std: float = 0.0
    mae_mean: float = 0.0
    mae_std: float = 0.0
    r2_mean: float = 0.0
    r2_std: float = 0.0
    directional_accuracy_mean: float = 0.0
    directional_accuracy_std: float = 0.0


class WalkForwardValidator:
    """Execute walk-forward validation across N rolling folds."""

    def __init__(self, n_folds: int = 5, initial_train_ratio: float = 0.5):
        if n_folds < 2:
            raise ValueError("n_folds must be >= 2.")
        if not 0.3 <= initial_train_ratio <= 0.8:
            raise ValueError("initial_train_ratio must be in [0.3, 0.8].")
        self.n_folds = n_folds
        self.initial_train_ratio = initial_train_ratio

    def _make_folds(self, n_rows: int) -> list[tuple[int, int, int, int]]:
        """
        Return list of (train_start, train_end, test_start, test_end) index tuples.
        Expanding window: train_start is always 0; train_end grows each fold.
        """
        initial = int(n_rows * self.initial_train_ratio)
        remaining = n_rows - initial
        fold_size = remaining // self.n_folds
        if fold_size < 20:
            raise InsufficientDataError(
                f"Each fold would have only {fold_size} test rows (need >= 20). "
                f"Try fewer folds or more data."
            )

        folds = []
        for i in range(self.n_folds):
            train_end = initial + i * fold_size
            test_end = train_end + fold_size if i < self.n_folds - 1 else n_rows
            folds.append((0, train_end, train_end, test_end))
        return folds

    def validate(
        self,
        X: pd.DataFrame,
        y: pd.Series,
        model_factory,
        model_type: str,
        symbol: str,
        horizon: int,
    ) -> WalkForwardReport:
        """Run walk-forward validation. `model_factory` is a zero-arg callable."""
        if len(X) < 200:
            raise InsufficientDataError(
                f"Need >= 200 rows for walk-forward (got {len(X)})."
            )

        folds = self._make_folds(len(X))
        report = WalkForwardReport(
            model_type=model_type,
            symbol=symbol,
            horizon=horizon,
            n_folds=self.n_folds,
        )

        rmse_list, mae_list, r2_list, dir_list = [], [], [], []

        for i, (tr_s, tr_e, te_s, te_e) in enumerate(folds, start=1):
            X_train = X.iloc[tr_s:tr_e]
            y_train = y.iloc[tr_s:tr_e]
            X_test = X.iloc[te_s:te_e]
            y_test = y.iloc[te_s:te_e]

            # Fresh model each fold (no state carried over)
            model = model_factory()
            model.fit(X_train, y_train)

            y_pred = model.predict(X_test)

            # Deep models produce NaN for warmup rows — mask them out
            valid = ~np.isnan(y_pred)
            if valid.sum() < 5:
                logger.warning("fold_too_few_valid_preds", extra={"fold": i})
                continue

            y_t = y_test.values[valid]
            y_p = y_pred[valid]

            from app.domain.evaluation.metrics import regression_metrics
            m = regression_metrics(y_t, y_p)

            true_sign = np.sign(y_t)
            pred_sign = np.sign(y_p)
            mask = true_sign != 0
            dir_acc = float(np.mean(true_sign[mask] == pred_sign[mask])) if mask.any() else 0.5

            fold_result = FoldResult(
                fold=i,
                train_rows=len(X_train),
                test_rows=int(valid.sum()),
                train_start=str(X_train.index[0].date()),
                train_end=str(X_train.index[-1].date()),
                test_start=str(X_test.index[0].date()),
                test_end=str(X_test.index[-1].date()),
                rmse=m["rmse"],
                mae=m["mae"],
                r2=m["r2"],
                directional_accuracy=dir_acc,
            )
            report.folds.append(fold_result)
            rmse_list.append(m["rmse"])
            mae_list.append(m["mae"])
            r2_list.append(m["r2"])
            dir_list.append(dir_acc)

        if not report.folds:
            raise InsufficientDataError("All folds failed to produce predictions.")

        report.rmse_mean = float(np.mean(rmse_list))
        report.rmse_std = float(np.std(rmse_list))
        report.mae_mean = float(np.mean(mae_list))
        report.mae_std = float(np.std(mae_list))
        report.r2_mean = float(np.mean(r2_list))
        report.r2_std = float(np.std(r2_list))
        report.directional_accuracy_mean = float(np.mean(dir_list))
        report.directional_accuracy_std = float(np.std(dir_list))

        return report