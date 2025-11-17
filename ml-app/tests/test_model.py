import sys
import os

import pytest
import numpy as np

sys.path.append(os.path.join(os.path.dirname(__file__), "..", "src"))

from data_loader import load_iris_data
from model import IrisClassifier


class TestIrisClassifier:
    def setup_method(self):
        """Setup method that runs before each test"""
        self.X_train, self.X_test, self.y_train, self.y_test = load_iris_data(
            test_size=0.3, random_state=42
        )
        self.classifier = IrisClassifier()

    def test_model_initialization(self):
        """Test that model initializes correctly"""
        assert not self.classifier.is_trained
        assert self.classifier.model is not None

    def test_model_training(self):
        """Test model training functionality"""
        self.classifier.train(self.X_train, self.y_train)
        assert self.classifier.is_trained

    def test_model_prediction(self):
        """Test model prediction functionality"""
        self.classifier.train(self.X_train, self.y_train)
        predictions = self.classifier.predict(self.X_test[:5])
        assert len(predictions) == 5
        assert all(isinstance(pred, (np.int32, np.int64, int)) for pred in predictions)

    def test_model_evaluation(self):
        """Test model evaluation functionality"""
        self.classifier.train(self.X_train, self.y_train)
        accuracy, report = self.classifier.evaluate(self.X_test, self.y_test)

        assert 0 <= accuracy <= 1
        assert isinstance(report, str)
        assert "precision" in report.lower()

    def test_model_save_load(self, tmp_path):
        """Test model saving and loading"""
        self.classifier.train(self.X_train, self.y_train)

        # Save model
        save_path = tmp_path / "test_model.pkl"
        self.classifier.save_model(str(save_path))
        assert save_path.exists()

        # Load model
        new_classifier = IrisClassifier()
        new_classifier.load_model(str(save_path))
        assert new_classifier.is_trained

        # Verify predictions match
        original_pred = self.classifier.predict(self.X_test[:5])
        loaded_pred = new_classifier.predict(self.X_test[:5])
        assert np.array_equal(original_pred, loaded_pred)


def test_data_loading():
    """Test data loading functionality"""
    X_train, X_test, y_train, y_test = load_iris_data()

    assert X_train.shape[1] == 4  # 4 features
    assert len(np.unique(y_train)) == 3  # 3 classes
    assert len(X_train) + len(X_test) == 150  # Total samples


def test_model_accuracy_threshold():
    """Test that model achieves reasonable accuracy"""
    X_train, X_test, y_train, y_test = load_iris_data(random_state=42)
    classifier = IrisClassifier(random_state=42)

    classifier.train(X_train, y_train)
    accuracy, _ = classifier.evaluate(X_test, y_test)

    # Iris dataset should achieve at least 90% accuracy
    assert accuracy >= 0.90, f"Model accuracy {accuracy:.3f} is below threshold 0.90"


def test_prediction_probabilities():
    """Test that prediction probabilities sum to 1"""
    from data_loader import load_iris_data

    X_train, X_test, y_train, y_test = load_iris_data(random_state=42)
    classifier = IrisClassifier(random_state=42)
    classifier.train(X_train, y_train)

    # Get probabilities for first test sample
    probabilities = classifier.model.predict_proba(X_test[:1])[0]

    # Probabilities should sum to 1
    assert abs(sum(probabilities) - 1.0) < 1e-6, "Probabilities do not sum to 1"

    # All probabilities should be non-negative
    assert all(p >= 0 for p in probabilities), "Negative probability found"


def test_feature_names_consistency():
    """Test that feature names are consistent"""
    from data_loader import get_feature_names, get_target_names

    feature_names = get_feature_names()
    target_names = get_target_names()

    assert len(feature_names) == 4, f"Expected 4 features, got {len(feature_names)}"
    assert len(target_names) == 3, f"Expected 3 target classes, got {len(target_names)}"

    # Check that feature names contain expected keywords
    expected_features = ["sepal", "petal", "length", "width"]
    feature_text = " ".join(feature_names).lower()
    for expected in expected_features:
        assert (
            expected in feature_text
        ), f"Expected feature keyword '{expected}' not found"


def test_model_error_handling():
    """Test error handling for untrained model"""
    classifier = IrisClassifier()

    # Should raise error when predicting with untrained model
    with pytest.raises(ValueError, match="Model must be trained"):
        classifier.predict([[1, 2, 3, 4]])

    # Should raise error when evaluating untrained model
    with pytest.raises(ValueError, match="Model must be trained"):
        classifier.evaluate([[1, 2, 3, 4]], [0])

    # Should raise error when saving untrained model
    with pytest.raises(ValueError, match="Model must be trained"):
        classifier.save_model("test.pkl")
