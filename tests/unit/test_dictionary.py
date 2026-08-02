"""Dictionary / JLPT / frequency lookup tests."""

from pathlib import Path

from speech2anki.dictionary.jmdict import JMdictDictionary
from speech2anki.frequency.bccwj import FrequencyLookup
from speech2anki.jlpt.lookup import JlptLookup


def test_jmdict_lookup(tmp_db: Path) -> None:
    dic = JMdictDictionary(tmp_db)
    hits = dic.lookup("日本語")
    assert hits
    assert "Japanese" in hits[0].gloss_en
    assert dic.best_meaning("存在しない語") is None
    dic.close()


def test_jlpt_and_frequency(tmp_db: Path) -> None:
    jlpt = JlptLookup(tmp_db)
    freq = FrequencyLookup(tmp_db)
    assert jlpt.level("話す") == "N5"
    assert freq.rank("話す") == 200
    jlpt.close()
    freq.close()
