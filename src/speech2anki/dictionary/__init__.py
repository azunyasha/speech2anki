"""Dictionary package."""

from speech2anki.dictionary.jmdict import DictionaryEntry, JMdictDictionary
from speech2anki.dictionary.schema import init_schema

__all__ = ["DictionaryEntry", "JMdictDictionary", "init_schema"]
