"""Sentence feature scaling for the pinned Rasa 3.6 pipeline."""
from rasa.engine.recipes.default_recipe import DefaultV1Recipe
from rasa.nlu.featurizers.sparse_featurizer.regex_featurizer import RegexFeaturizer


@DefaultV1Recipe.register(DefaultV1Recipe.ComponentType.MESSAGE_FEATURIZER, is_trainable=True)
class ContextFeatures(RegexFeaturizer):
    """Give context cues enough weight to compete with long character vectors."""

    @staticmethod
    def get_default_config():
        return {**RegexFeaturizer.get_default_config(), "weights": {}}

    def _features_for_patterns(self, message, attribute):
        sequence, sentence = super()._features_for_patterns(message, attribute)
        if sentence is not None:
            weights = self._config["weights"]
            for i, col in enumerate(sentence.col):
                name = self.known_patterns[col]["name"]
                sentence.data[i] *= weights.get(name, 1.0)
        return sequence, sentence
