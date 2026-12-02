# -*- coding: utf-8 -*-

init -1000 python:
    import json
    import os
    import re as _bm_re

    class _BmDummyPoem(object):
        def __getattr__(self, _name):
            return u""

    def _bm_is_russian_lang(_lang):
        try:
            if _lang is None:
                return False
            return str(_lang).lower() in ("russian", "ru")
        except Exception:
            return False

    def _bm_json_translation_is_enabled():
        try:
            return _bm_is_russian_lang(getattr(preferences, "language", None))
        except Exception:
            return False

    def _bm_ru_btn_font():
        return globals().get("_bm_ui_bold", globals().get("_bm_ui_regular", "DejaVuSans.ttf"))

    _bm_pref_strings = {
        "russian": {
            "settings": u"Настройки",
            "display": u"Экран",
            "windowed": u"В окне",
            "fullscreen": u"Полный экран",
            "skip": u"Перемотка",
            "unseen_text": u"Весь текст",
            "after_choices": u"После выбора",
            "language": u"Язык",
            "turkish": u"Турецкий",
            "english": u"Английский",
            "russian": u"Русский",
            "text_speed": u"Скорость текста",
            "auto_forward": u"Интервал авточтения",
            "music_volume": u"Громкость музыки",
            "sound_volume": u"Громкость звуков",
            "voice_volume": u"Громкость голоса",
            "test": u"Тест",
            "mute_all": u"Отключить всё",
        },
        "english": {
            "settings": u"Settings",
            "display": u"Display",
            "windowed": u"Windowed",
            "fullscreen": u"Fullscreen",
            "skip": u"Skip",
            "unseen_text": u"Unseen Text",
            "after_choices": u"After Choices",
            "language": u"Language",
            "turkish": u"Turkce",
            "english": u"English",
            "russian": u"РУССКИЙ",
            "text_speed": u"Text Speed",
            "auto_forward": u"Auto-Forward Time",
            "music_volume": u"Music Volume",
            "sound_volume": u"Sound Volume",
            "voice_volume": u"Voice Volume",
            "test": u"Test",
            "mute_all": u"Mute All",
        },
        "turkish": {
            "settings": u"Ayarlar",
            "display": u"Görüntü",
            "windowed": u"Pencereli",
            "fullscreen": u"Tam Ekran",
            "skip": u"İleri Sarma",
            "unseen_text": u"Görünmeyen Metinler",
            "after_choices": u"Seçim Sonrası",
            "language": u"Dil / Language",
            "turkish": u"Türkçe",
            "english": u"English",
            "russian": u"РУССКИЙ",
            "text_speed": u"Metin Hızı",
            "auto_forward": u"Otomatik İleri Alma Süresi",
            "music_volume": u"Müzik Seviyesi",
            "sound_volume": u"Ses Seviyesi",
            "voice_volume": u"Konuşma Seviyesi",
            "test": u"Test",
            "mute_all": u"Hepsini Kapat",
        },
    }

    def _bm_pref_tr(_key):
        try:
            _lang = getattr(preferences, "language", None)
            if _bm_is_russian_lang(_lang):
                _bucket = "russian"
            elif _lang is not None and str(_lang).lower().startswith("en"):
                _bucket = "english"
            else:
                _bucket = "turkish"
            return _bm_pref_strings[_bucket].get(_key, _bm_pref_strings["english"].get(_key, u""))
        except Exception:
            return _bm_pref_strings["english"].get(_key, u"")

    _bm_orig_char_quotes = {}

    def _bm_sync_character_quotes(_enable_ru):
        try:
            _enable_ru = bool(_enable_ru)
            _adv_cls = getattr(store, "ADVCharacter", None)
            _sd = getattr(store, "__dict__", None)
            if not isinstance(_sd, dict):
                return
            for _val in list(_sd.values()):
                if _adv_cls is not None:
                    if not isinstance(_val, _adv_cls):
                        continue
                else:
                    if not (hasattr(_val, "what_prefix") and hasattr(_val, "what_suffix") and hasattr(_val, "do_say")):
                        continue
                _cid = id(_val)
                if _cid not in _bm_orig_char_quotes:
                    _bm_orig_char_quotes[_cid] = (
                        getattr(_val, "what_prefix", u""),
                        getattr(_val, "what_suffix", u""),
                    )
                _orig_pre, _orig_suf = _bm_orig_char_quotes[_cid]
                if _enable_ru:
                    if _orig_pre and _orig_pre.strip() in (u'"', u"'", u"«", u"“"):
                        _val.what_prefix = u""
                    if _orig_suf and _orig_suf.strip() in (u'"', u"'", u"»", u"”"):
                        _val.what_suffix = u""
                else:
                    _val.what_prefix = _orig_pre
                    _val.what_suffix = _orig_suf
        except Exception:
            pass

    def _bm_sync_fonts_now(_lang_override="UNSET"):
        try:
            _enable_ru = _bm_json_translation_is_enabled() if _lang_override == "UNSET" else _bm_is_russian_lang(_lang_override)
            _fn = globals().get("_bm_sync_cyrillic_fonts")
            if _fn is not None:
                _fn(_enable_ru)
            _bm_sync_character_quotes(_enable_ru)
        except Exception:
            pass

    def _bm_install_translation_guards():
        if not hasattr(renpy, "translation"):
            return

        if hasattr(renpy.translation, "new_change_language") and not getattr(renpy.translation.new_change_language, "_bm_guarded_v30", False):
            _orig_new_cl = renpy.translation.new_change_language

            def _bm_guarded_new_cl(_tl, _lang, *args, **kwargs):
                for _attempt in range(120):
                    try:
                        _res = _orig_new_cl(_tl, _lang, *args, **kwargs)
                        _bm_sync_fonts_now(_lang)
                        return _res
                    except NameError as _ne:
                        _m = _bm_re.search(r"name '([a-zA-Z0-9_]+)' is not defined", str(_ne))
                        if _m:
                            setattr(renpy.store, _m.group(1), _BmDummyPoem())
                            continue
                        raise

            _bm_guarded_new_cl._bm_guarded_v30 = True
            renpy.translation.new_change_language = _bm_guarded_new_cl

        if hasattr(renpy.translation, "change_language") and not getattr(renpy.translation.change_language, "_bm_guarded_v30", False):
            _orig_cl = renpy.translation.change_language

            def _bm_guarded_cl(_lang, *args, **kwargs):
                for _attempt in range(120):
                    try:
                        _res = _orig_cl(_lang, *args, **kwargs)
                        _bm_sync_fonts_now(_lang)
                        return _res
                    except NameError as _ne:
                        _m = _bm_re.search(r"name '([a-zA-Z0-9_]+)' is not defined", str(_ne))
                        if _m:
                            setattr(renpy.store, _m.group(1), _BmDummyPoem())
                            continue
                        raise

            _bm_guarded_cl._bm_guarded_v30 = True
            renpy.translation.change_language = _bm_guarded_cl

    try:
        _bm_install_translation_guards()
    except Exception:
        pass

    _bm_json_cache = {}
    _bm_json_upper = {}
    _bm_json_upper_duplicates = set()
    _bm_json_lower = {}
    _bm_json_lower_duplicates = set()
    _bm_candidates = []

    _bm_ui_aliases = {
        u"AYARLAR": (u"Настройки", u"НАСТРОЙКИ"),
        u"SETTINGS": (u"Настройки", u"НАСТРОЙКИ"),
        u"DEVAM ET": (u"Продолжить", u"ПРОДОЛЖИТЬ"),
        u"CONTINUE": (u"Продолжить", u"ПРОДОЛЖИТЬ"),
        u"YENI OYUN": (u"Новая игра", u"НОВАЯ ИГРА"),
        u"YENİ OYUN": (u"Новая игра", u"НОВАЯ ИГРА"),
        u"NEW GAME": (u"Новая игра", u"НОВАЯ ИГРА"),
        u"GALERI": (u"Галерея", u"ГАЛЕРЕЯ"),
        u"GALERİ": (u"Галерея", u"ГАЛЕРЕЯ"),
        u"GALLERY": (u"Галерея", u"ГАЛЕРЕЯ"),
        u"OYUNU YUKLE": (u"Загрузить игру", u"ЗАГРУЗИТЬ ИГРУ"),
        u"OYUNU YÜKLE": (u"Загрузить игру", u"ЗАГРУЗИТЬ ИГРУ"),
        u"LOAD GAME": (u"Загрузить игру", u"ЗАГРУЗИТЬ ИГРУ"),
        u"SAVE GAME": (u"Сохранить игру", u"СОХРАНИТЬ ИГРУ"),
        u"KATKIDA BULUNANLAR": (u"Авторы", u"АВТОРЫ"),
        u"CONTRIBUTORS": (u"Авторы", u"АВТОРЫ"),
        u"YARDIM": (u"Помощь", u"ПОМОЩЬ"),
        u"HELP": (u"Помощь", u"ПОМОЩЬ"),
        u"CIKIS": (u"Выход", u"ВЫХОД"),
        u"ÇIKIŞ": (u"Выход", u"ВЫХОД"),
        u"QUIT": (u"Выход", u"ВЫХОД"),
        u"GERI DÖN": (u"Назад", u"НАЗАД"),
        u"GERİ DÖN": (u"Назад", u"НАЗАД"),
        u"RETURN": (u"Назад", u"НАЗАД"),
        u"MAIN MENU": (u"Главное меню", u"ГЛАВНОЕ МЕНЮ"),
        u"HISTORY": (u"История", u"ИСТОРИЯ"),
        u"GÖRÜNTÜ": (u"Экран", u"ЭКРАН"),
        u"DISPLAY": (u"Экран", u"ЭКРАН"),
        u"PENCERELI": (u"В окне", u"В ОКНЕ"),
        u"PENCERELİ": (u"В окне", u"В ОКНЕ"),
        u"WINDOW": (u"В окне", u"В ОКНЕ"),
        u"WINDOWED": (u"В окне", u"В ОКНЕ"),
        u"TAM EKRAN": (u"Полный экран", u"ПОЛНЫЙ ЭКРАН"),
        u"FULLSCREEN": (u"Полный экран", u"ПОЛНЫЙ ЭКРАН"),
        u"ILERI SARMA": (u"Перемотка", u"ПЕРЕМОТКА"),
        u"İLERI SARMA": (u"Перемотка", u"ПЕРЕМОТКА"),
        u"SKIP": (u"Перемотка", u"ПЕРЕМОТКА"),
        u"GÖRÜNMEYEN METINLER": (u"Весь текст", u"ВЕСЬ ТЕКСТ"),
        u"GÖRÜNMEYEN METİNLER": (u"Весь текст", u"ВЕСЬ ТЕКСТ"),
        u"GORUNMEYEN METINLER": (u"Весь текст", u"ВЕСЬ ТЕКСТ"),
        u"UNSEEN TEXT": (u"Весь текст", u"ВЕСЬ ТЕКСТ"),
        u"SEÇIM SONRASI": (u"После выбора", u"ПОСЛЕ ВЫБОРА"),
        u"SEÇİM SONRASI": (u"После выбора", u"ПОСЛЕ ВЫБОРА"),
        u"SECIM SONRASI": (u"После выбора", u"ПОСЛЕ ВЫБОРА"),
        u"AFTER CHOICES": (u"После выбора", u"ПОСЛЕ ВЫБОРА"),
        u"DIL / LANGUAGE": (u"Язык", u"ЯЗЫК"),
        u"DİL / LANGUAGE": (u"Язык", u"ЯЗЫК"),
        u"LANGUAGE": (u"Язык", u"ЯЗЫК"),
        u"TURKCE": (u"Турецкий", u"ТУРЕЦКИЙ"),
        u"TÜRKÇE": (u"Турецкий", u"ТУРЕЦКИЙ"),
        u"TURKISH": (u"Турецкий", u"ТУРЕЦКИЙ"),
        u"ENGLISH": (u"Английский", u"АНГЛИЙСКИЙ"),
        u"METIN HIZI": (u"Скорость текста", u"СКОРОСТЬ ТЕКСТА"),
        u"METİN HIZI": (u"Скорость текста", u"СКОРОСТЬ ТЕКСТА"),
        u"TEXT SPEED": (u"Скорость текста", u"СКОРОСТЬ ТЕКСТА"),
        u"OTOMATIK ILERI ALMA SÜRESI": (u"Интервал авточтения", u"ИНТЕРВАЛ АВТОЧТЕНИЯ"),
        u"OTOMATİK İLERİ ALMA SÜRESİ": (u"Интервал авточтения", u"ИНТЕРВАЛ АВТОЧТЕНИЯ"),
        u"AUTO-FORWARD TIME": (u"Интервал авточтения", u"ИНТЕРВАЛ АВТОЧТЕНИЯ"),
        u"MÜZIK SEVIYESI": (u"Громкость музыки", u"ГРОМКОСТЬ МУЗЫКИ"),
        u"MÜZİK SEVİYESİ": (u"Громкость музыки", u"ГРОМКОСТЬ МУЗЫКИ"),
        u"MUSIC VOLUME": (u"Громкость музыки", u"ГРОМКОСТЬ МУЗЫКИ"),
        u"SES SEVIYESI": (u"Громкость звуков", u"ГРОМКОСТЬ ЗВУКОВ"),
        u"SES SEVİYESİ": (u"Громкость звуков", u"ГРОМКОСТЬ ЗВУКОВ"),
        u"SOUND VOLUME": (u"Громкость звуков", u"ГРОМКОСТЬ ЗВУКОВ"),
        u"HEPSINI KAPAT": (u"Отключить всё", u"ОТКЛЮЧИТЬ ВСЁ"),
        u"HEPSİNİ KAPAT": (u"Отключить всё", u"ОТКЛЮЧИТЬ ВСЁ"),
        u"MUTE ALL": (u"Отключить всё", u"ОТКЛЮЧИТЬ ВСЁ"),
        u"EMPTY SLOT": (u"Пустой слот", u"ПУСТОЙ СЛОТ"),
        u"BOŞ SLOT": (u"Пустой слот", u"ПУСТОЙ СЛОТ"),
        u"AUTOMATIC SAVES": (u"Автосохранения", u"АВТОСОХРАНЕНИЯ"),
        u"QUICK SAVES": (u"Быстрые сохранения", u"БЫСТРЫЕ СОХРАНЕНИЯ"),
        u"SAVE": (u"Сохранить", u"СОХРАНИТЬ"),
        u"LOAD": (u"Загрузить", u"ЗАГРУЗИТЬ"),
        u"PLEASE ENTER YOUR NAME": (u"Пожалуйста, введите ваше имя", u"ПОЖАЛУЙСТА, ВВЕДИТЕ ВАШЕ ИМЯ"),
        u"PLEASE ENTER YOUR NAME.": (u"Пожалуйста, введите ваше имя.", u"ПОЖАЛУЙСТА, ВВЕДИТЕ ВАШЕ ИМЯ."),
        u"THIS MOD IS AN UNOFFICIAL FAN WORK, UNAFFILIATED WITH TEAM SALVATO.": (
            u"Этот мод — неофициальная фанатская работа, не связанная с Team Salvato.",
            u"ЭТОТ МОД — НЕОФИЦИАЛЬНАЯ ФАНАТСКАЯ РАБОТА, НЕ СВЯЗАННАЯ С TEAM SALVATO.",
        ),
        u"(OYUN OTOMATIK OLARAK KAYDEDILECEKTIR.)": (
            u"(Игра будет сохранена автоматически.)",
            u"(ИГРА БУДЕТ СОХРАНЕНА АВТОМАТИЧЕСКИ.)",
        ),
        u"(OYUN OTOMATİK OLARAK KAYDEDİLECEKTİR.)": (
            u"(Игра будет сохранена автоматически.)",
            u"(ИГРА БУДЕТ СОХРАНЕНА АВТОМАТИЧЕСКИ.)",
        ),
    }

    _bm_days_ru = {
        u"monday": u"Понедельник", u"mon": u"Пн",
        u"tuesday": u"Вторник", u"tue": u"Вт",
        u"wednesday": u"Среда", u"wed": u"Ср",
        u"thursday": u"Четверг", u"thu": u"Чт",
        u"friday": u"Пятница", u"fri": u"Пт",
        u"saturday": u"Суббота", u"sat": u"Сб",
        u"sunday": u"Воскресенье", u"sun": u"Вс",
        u"pazartesi": u"Понедельник",
        u"salı": u"Вторник", u"sali": u"Вторник",
        u"çarşamba": u"Среда", u"carsamba": u"Среда",
        u"perşembe": u"Четверг", u"persembe": u"Четверг",
        u"cuma": u"Пятница",
        u"cumartesi": u"Суббота",
        u"pazar": u"Воскресенье",
    }
    _bm_months_ru = {
        u"january": u"января", u"jan": u"янв",
        u"february": u"февраля", u"feb": u"фев",
        u"march": u"марта", u"mar": u"мар",
        u"april": u"апреля", u"apr": u"апр",
        u"may": u"мая",
        u"june": u"июня", u"jun": u"июн",
        u"july": u"июля", u"jul": u"июл",
        u"august": u"августа", u"aug": u"авг",
        u"september": u"сентября", u"sep": u"сен",
        u"october": u"октября", u"oct": u"окт",
        u"november": u"ноября", u"nov": u"ноя",
        u"december": u"декабря", u"dec": u"дек",
        u"ocak": u"января",
        u"şubat": u"февраля", u"subat": u"февраля",
        u"mart": u"марта",
        u"nisan": u"апреля",
        u"mayıs": u"мая", u"mayis": u"мая",
        u"haziran": u"июня",
        u"temmuz": u"июля",
        u"ağustos": u"августа", u"agustos": u"августа",
        u"eylül": u"сентября", u"eylul": u"сентября",
        u"ekim": u"октября",
        u"kasım": u"ноября", u"kasim": u"ноября",
        u"aralık": u"декабря", u"aralik": u"декабря",
    }
    _bm_hash_tag_re = _bm_re.compile(r"^(\{#[^}]+\})(.*)$", _bm_re.S)
    _bm_save_time_en_re = _bm_re.compile(
        ur"^([A-Za-z\u00c7\u00e7\u011e\u011f\u0130\u0131\u00d6\u00f6\u015e\u015f\u00dc\u00fc]+),?\s+([A-Za-z\u00c7\u00e7\u011e\u011f\u0130\u0131\u00d6\u00f6\u015e\u015f\u00dc\u00fc]+)\s+(\d{1,2}),?\s+(\d{4}),?\s+(\d{1,2}:\d{2})(?:\s*(AM|PM))?$",
        _bm_re.U | _bm_re.I,
    )
    _bm_save_time_dmy_re = _bm_re.compile(
        ur"^([A-Za-z\u00c7\u00e7\u011e\u011f\u0130\u0131\u00d6\u00f6\u015e\u015f\u00dc\u00fc]+),?\s+(\d{1,2})\s+([A-Za-z\u00c7\u00e7\u011e\u011f\u0130\u0131\u00d6\u00f6\u015e\u015f\u00dc\u00fc]+),?\s+(\d{4}),?\s+(\d{1,2}:\d{2})(?:\s*(AM|PM))?$",
        _bm_re.U | _bm_re.I,
    )
    _bm_save_time_iso_re = _bm_re.compile(
        r"^(\d{4})-(\d{1,2})-(\d{1,2})[ T](\d{1,2}:\d{2})$",
        _bm_re.U,
    )
    _bm_outer_tags_re = _bm_re.compile(
        r"^((?:\{[^{}]+\})+)(.*?)((?:\{/[^{}]+\}|\{nw\}|\{fast\}|\{w(?:=[0-9.]+)?\})*)$",
        _bm_re.S,
    )
    _bm_trailing_ctrl_re = _bm_re.compile(r"^(.*?)((?:\{nw\}|\{fast\}|\{w(?:=[0-9.]+)?\})+)$", _bm_re.S)
    _bm_latin_laugh_re = _bm_re.compile(u'^[ \x22\x27\u00ab\u00bb]*[AHah\\s!?.,~-]+[ \x22\x27\u00ab\u00bb]*$')

    def _bm_save_clock_ru(_clock, _ampm=None):
        if not _ampm:
            return _clock
        try:
            _hour_s, _minute_s = _clock.split(":", 1)
            _hour = int(_hour_s)
            _ampm = _ampm.upper()
            if _ampm == "AM" and _hour == 12:
                _hour = 0
            elif _ampm == "PM" and _hour < 12:
                _hour += 12
            return u"{0:02d}:{1}".format(_hour, _minute_s)
        except Exception:
            return _clock

    def _bm_translate_save_time(_s):
        if not _s:
            return None
        _prefix = u""
        _body = _s.strip()
        _hm = _bm_hash_tag_re.match(_body)
        if _hm:
            _prefix = _hm.group(1)
            _body = _hm.group(2).strip()

        _tm = _bm_save_time_en_re.match(_body)
        if _tm:
            _d_key = _tm.group(1).lower()
            _m_key = _tm.group(2).lower()
            if _d_key in _bm_days_ru and _m_key in _bm_months_ru:
                _clock = _bm_save_clock_ru(_tm.group(5), _tm.group(6))
                return _prefix + u"{0}, {1} {2} {3} г., {4}".format(
                    _bm_days_ru[_d_key], _tm.group(3), _bm_months_ru[_m_key], _tm.group(4), _clock
                )

        _tm2 = _bm_save_time_dmy_re.match(_body)
        if _tm2:
            _d_key = _tm2.group(1).lower()
            _m_key = _tm2.group(3).lower()
            if _d_key in _bm_days_ru and _m_key in _bm_months_ru:
                _clock = _bm_save_clock_ru(_tm2.group(5), _tm2.group(6))
                return _prefix + u"{0}, {1} {2} {3} г., {4}".format(
                    _bm_days_ru[_d_key], _tm2.group(2), _bm_months_ru[_m_key], _tm2.group(4), _clock
                )

        _tm3 = _bm_save_time_iso_re.match(_body)
        if _tm3:
            _months = (
                u"января", u"февраля", u"марта", u"апреля", u"мая", u"июня",
                u"июля", u"августа", u"сентября", u"октября", u"ноября", u"декабря",
            )
            try:
                _month_number = int(_tm3.group(2))
                if 1 <= _month_number <= 12:
                    return _prefix + u"{0} {1} {2} г., {3}".format(
                        int(_tm3.group(3)), _months[_month_number - 1], _tm3.group(1), _tm3.group(4)
                    )
            except Exception:
                pass
        return None

    def _bm_strip_outer_quotes(_s):
        if not _s:
            return _s
        _lead_tags = u""
        _trail_tags = u""
        _core = _s
        _om = _bm_outer_tags_re.match(_core)
        if _om and _om.group(2):
            _lead_tags = _om.group(1)
            _core = _om.group(2)
            _trail_tags = _om.group(3)
        else:
            _cm = _bm_trailing_ctrl_re.match(_core)
            if _cm and _cm.group(1):
                _core = _cm.group(1)
                _trail_tags = _cm.group(2)

        _st = _core.strip()
        if len(_st) >= 2:
            if (_st[0] == u'"' and _st[-1] == u'"') or (_st[0] == u"\u201c" and _st[-1] == u"\u201d"):
                return _lead_tags + _st[1:-1] + _trail_tags
        return _s

    try:
        _bm_game_dir = os.path.abspath(config.gamedir)
        _bm_root_dir = os.path.abspath(os.path.join(_bm_game_dir, os.pardir))
        _bm_candidates.append(os.path.join(_bm_root_dir, "bad_memories_ru_cache.json"))
    except Exception:
        pass

    try:
        _bm_basedir_candidate = os.path.abspath(os.path.join(config.basedir, "bad_memories_ru_cache.json"))
        if _bm_basedir_candidate not in _bm_candidates:
            _bm_candidates.append(_bm_basedir_candidate)
    except Exception:
        pass

    try:
        _bm_game_candidate = os.path.join(os.path.abspath(config.gamedir), "bad_memories_ru_cache.json")
        if _bm_game_candidate not in _bm_candidates:
            _bm_candidates.append(_bm_game_candidate)
    except Exception:
        pass

    try:
        _bm_string_types = (basestring,)
    except NameError:
        _bm_string_types = (str,)

    for _bm_candidate in _bm_candidates:
        try:
            if not os.path.isfile(_bm_candidate):
                continue
            _bm_file = open(_bm_candidate, "rb")
            try:
                _bm_raw = _bm_file.read()
            finally:
                _bm_file.close()
            if _bm_raw.startswith(b"\xef\xbb\xbf"):
                _bm_raw = _bm_raw[3:]
            _bm_loaded = json.loads(_bm_raw.decode("utf-8"))
            if not hasattr(_bm_loaded, "items"):
                continue
            _bm_temp_cache = {}
            for _bm_key, _bm_value in _bm_loaded.items():
                if isinstance(_bm_key, _bm_string_types) and isinstance(_bm_value, _bm_string_types) and _bm_value != u"":
                    _bm_temp_cache[_bm_key] = _bm_value
            if _bm_temp_cache:
                _bm_json_cache.update(_bm_temp_cache)
                break
        except Exception:
            pass

    for _bm_key, _bm_value in _bm_json_cache.items():
        try:
            _bm_norm = _bm_key.upper()
            if _bm_norm in _bm_json_upper:
                _bm_json_upper_duplicates.add(_bm_norm)
            else:
                _bm_json_upper[_bm_norm] = _bm_value
        except Exception:
            pass
        try:
            _bm_norm_lower = _bm_key.lower()
            if _bm_norm_lower in _bm_json_lower:
                _bm_json_lower_duplicates.add(_bm_norm_lower)
            else:
                _bm_json_lower[_bm_norm_lower] = _bm_value
        except Exception:
            pass
    for _bm_norm in _bm_json_upper_duplicates:
        if _bm_norm in _bm_json_upper:
            del _bm_json_upper[_bm_norm]
    for _bm_norm in _bm_json_lower_duplicates:
        if _bm_norm in _bm_json_lower:
            del _bm_json_lower[_bm_norm]

    try:
        config.default_language = "russian"
    except Exception:
        pass

    def _bm_translit_laugh(_s):
        if not _s or len(_s) < 6:
            return None
        if not _bm_latin_laugh_re.match(_s):
            return None
        _h_cnt = _s.count(u"H") + _s.count(u"h")
        _a_cnt = _s.count(u"A") + _s.count(u"a")
        if _h_cnt < 3 or _a_cnt < 2:
            return None
        return (
            _s.replace(u"A", u"А")
              .replace(u"H", u"Х")
              .replace(u"a", u"а")
              .replace(u"h", u"х")
        )

    def _bm_lookup_single(_s):
        _stripped = _s.strip()
        if not _stripped:
            return None

        # 1. Save slot date/time translation (with or without {#file_time})
        _st_tr = _bm_translate_save_time(_stripped)
        if _st_tr is not None:
            return _st_tr

        # 2. UI aliases with case preservation
        _norm = _stripped.upper()
        if _norm in _bm_ui_aliases:
            _title_val, _upper_val = _bm_ui_aliases[_norm]
            if _stripped.isupper():
                return _upper_val
            return _title_val

        # 3. Direct, stripped, and case-insensitive cache match
        if _s in _bm_json_cache:
            return _bm_json_cache[_s]
        if _stripped in _bm_json_cache:
            return _bm_json_cache[_stripped]
        if _norm in _bm_json_upper:
            return _bm_json_upper[_norm]
        try:
            _lower_norm = _stripped.lower()
            if _lower_norm in _bm_json_lower:
                return _bm_json_lower[_lower_norm]
        except Exception:
            pass

        # 4. Strip accidental outer dialogue quotes before lookup
        if len(_stripped) >= 3 and _stripped[0] == u'"' and _stripped[-1] == u'"':
            _inner = _stripped[1:-1]
            _res = _bm_lookup_single(_inner)
            if _res is not None:
                return _res

        # 5. Outer Ren'Py tags
        _om = _bm_outer_tags_re.match(_stripped)
        if _om and _om.group(2):
            _res = _bm_lookup_single(_om.group(2))
            if _res is not None:
                return _om.group(1) + _res + _om.group(3)

        _cm = _bm_trailing_ctrl_re.match(_stripped)
        if _cm and _cm.group(1):
            _res = _bm_lookup_single(_cm.group(1))
            if _res is not None:
                return _res + _cm.group(2)

        # 6. Highlighted Latin laugh spam
        _laugh = _bm_translit_laugh(_stripped)
        if _laugh is not None:
            return _laugh

        return None

    def _bm_json_lookup(_bm_text):
        try:
            if not isinstance(_bm_text, _bm_string_types) or not _bm_text:
                return _bm_text
            if not _bm_json_translation_is_enabled():
                return _bm_text

            _direct = _bm_lookup_single(_bm_text)
            if _direct is not None:
                return _bm_strip_outer_quotes(_direct)

            if u"\n" in _bm_text:
                _parts = _bm_text.split(u"\n")
                _changed = False
                _out = []
                for _p in _parts:
                    _tr = _bm_lookup_single(_p)
                    if _tr is not None and _tr != _p:
                        _out.append(_tr)
                        _changed = True
                    else:
                        _out.append(_p)
                if _changed:
                    return _bm_strip_outer_quotes(u"\n".join(_out))

            _unquoted = _bm_strip_outer_quotes(_bm_text)
            if _unquoted != _bm_text:
                return _unquoted
        except Exception:
            pass
        return _bm_text

    # Runtime female-speaker 1st-person grammatical gender normalizer
    _bm_fem_char_vars = set(["m", "s", "n", "y", "gm", "gs", "gn", "gy", "monika", "sayori", "natsuki", "yuri"])
    _bm_fem_name_tokens = (
        u"monika", u"sayori", u"natsuki", u"yuri",
        u"моника", u"саёри", u"сайори", u"нацуки", u"юри",
        u"m_name", u"s_name", u"n_name", u"y_name",
    )

    _bm_fem_exact_words = {
        u"был": u"была",
        u"мог": u"могла",
        u"смог": u"смогла",
        u"шёл": u"шла", u"шел": u"шла",
        u"пришёл": u"пришла", u"пришел": u"пришла",
        u"ушёл": u"ушла", u"ушел": u"ушла",
        u"пошёл": u"пошла", u"пошел": u"пошла",
        u"вышел": u"вышла",
        u"зашёл": u"зашла", u"зашел": u"зашла",
        u"вошёл": u"вошла", u"вошел": u"вошла",
        u"подошёл": u"подошла", u"подошел": u"подошла",
        u"прошёл": u"прошла", u"прошел": u"прошла",
        u"дошёл": u"дошла", u"дошел": u"дошла",
        u"нашёл": u"нашла", u"нашел": u"нашла",
        u"отошёл": u"отошла", u"отошел": u"отошла",
        u"сошёл": u"сошла", u"сошел": u"сошла",
        u"принёс": u"принесла", u"принес": u"принесла",
        u"унёс": u"унесла", u"унес": u"унесла",
        u"помог": u"помогла",
        u"спас": u"спасла",
        u"лёг": u"легла", u"лег": u"легла",
        u"привык": u"привыкла",
        u"исчез": u"исчезла",
        u"замёрз": u"замёрзла", u"замерз": u"замерзла",
        u"умер": u"умерла",
        u"ошибся": u"ошиблась",
        u"остался": u"осталась",
        u"вернулся": u"вернулась",
        u"проснулся": u"проснулась",
        u"улыбнулся": u"улыбнулась",
        u"рассмеялся": u"рассмеялась",
        u"расплакался": u"расплакалась",
        u"испугался": u"испугалась",
        u"удивился": u"удивилась",
        u"смутился": u"смутилась",
        u"расстроился": u"расстроилась",
        u"обиделся": u"обиделась",
        u"разозлился": u"разозлилась",
        u"успокоился": u"успокоилась",
        u"согласился": u"согласилась",
        u"отказался": u"отказалась",
        u"постарался": u"постаралась",
        u"старался": u"старалась",
        u"пытался": u"пыталась",
        u"попытался": u"попыталась",
        u"надеялся": u"надеялась",
        u"боялся": u"боялась",
        u"побоялся": u"побоялась",
        u"волновался": u"волновалась",
        u"разволновался": u"разволновалась",
        u"переживал": u"переживала",
        u"собирался": u"собиралась",
        u"догадался": u"догадалась",
        u"соскучился": u"соскучилась",
        u"рад": u"рада",
        u"готов": u"готова",
        u"уверен": u"уверена",
        u"должен": u"должна",
        u"счастлив": u"счастлива",
        u"доволен": u"довольна",
        u"благодарен": u"благодарна",
        u"согласен": u"согласна",
        u"прав": u"права",
        u"виноват": u"виновата",
        u"спокоен": u"спокойна",
        u"серьёзен": u"серьёзна", u"серьезен": u"серьезна",
        u"зол": u"зла",
        u"груб": u"груба",
        u"одинок": u"одинока",
        u"беспомощен": u"беспомощна",
        u"занят": u"занята",
        u"свободен": u"свободна",
        u"жив": u"жива",
        u"здоров": u"здорова",
        u"болен": u"больна",
        u"голоден": u"голодна",
        u"скучен": u"скучна",
        u"удивлён": u"удивлена", u"удивлен": u"удивлена",
        u"смущён": u"смущена", u"смущен": u"смущена",
        u"расстроен": u"расстроена",
        u"напуган": u"напугана",
        u"испуган": u"испугана",
        u"растерян": u"растеряна",
        u"обижен": u"обижена",
        u"разочарован": u"разочарована",
        u"взволнован": u"взволнована",
        u"напряжён": u"напряжена", u"напряжен": u"напряжена",
        u"подавлен": u"подавлена",
        u"сломлен": u"сломлена",
        u"истощён": u"истощена", u"истощен": u"истощена",
        u"вымотан": u"вымотана",
        u"влюблён": u"влюблена", u"влюблен": u"влюблена",
        u"тронут": u"тронута",
        u"польщён": u"польщена", u"польщен": u"польщена",
        u"милосерден": u"милосердна",
        u"сам": u"сама",
        u"один": u"одна",
        u"сонный": u"сонная",
        u"усталый": u"усталая",
        u"уставший": u"уставшая",
        u"грустный": u"грустная",
        u"счастливый": u"счастливая",
    }

    _bm_non_verb_l = set([
        u"стол", u"стул", u"пол", u"зал", u"файл", u"угол", u"смысл", u"бокал",
        u"журнал", u"сигнал", u"идеал", u"финал", u"канал", u"ритуал", u"портал",
        u"металл", u"узел", u"пепел", u"укол", u"символ", u"пароль", u"ангел",
        u"дьявол", u"титул", u"модуль", u"выстрел", u"предел", u"отдел", u"раздел",
        u"удел", u"пробел", u"прицел", u"стиль", u"материал", u"оригинал", u"сериал",
        u"фестиваль", u"квартал", u"кристалл", u"глагол", u"контроль", u"король",
        u"факел", u"мускул", u"чехол", u"раскол", u"оскал", u"орёл", u"орел",
        u"осёл", u"осел", u"котёл", u"котел", u"мел", u"бал", u"вал", u"пыл",
        u"тыл", u"ил", u"кил", u"кол", u"мол", u"вол", u"дол", u"гол", u"посол",
        u"профессионал", u"персонал", u"потенциал", u"криминал", u"терминал",
        u"интервал", u"интеграл", u"маргинал", u"скандал", u"генерал", u"адмирал",
        u"вандал", u"вокал", u"штурвал", u"овал", u"подвал", u"привал", u"провал",
    ])

    def _bm_match_case(_orig, _repl):
        if _orig.isupper():
            return _repl.upper()
        if _orig and _orig[0].isupper():
            return _repl[0].upper() + _repl[1:]
        return _repl

    def _bm_word_to_fem(_word):
        _low = _word.lower()
        if _low in _bm_fem_exact_words:
            return _bm_match_case(_word, _bm_fem_exact_words[_low])
        if _low in _bm_non_verb_l or len(_low) < 4:
            return None
        if _low.endswith(u"лся") and len(_low) >= 5:
            return _bm_match_case(_word, _low[:-3] + u"лась")
        if _low.endswith(u"л") and not _low.endswith((u"лл", u"ел", u"ёл")):
            if _low[-2] in u"аяиыуо":
                return _bm_match_case(_word, _low + u"а")
        if _low.endswith(u"ел") and len(_low) >= 5:
            if _low[-3] not in u"аеёиоуыэюя":
                return _bm_match_case(_word, _low + u"а")
        return None

    _bm_fem_filler_p1 = (
        u"(?:(?:не|же|ведь|бы|уже|просто|тоже|всегда|никогда|даже|действительно|правда|честно|"
        u"наверное|кажется|видимо|очень|так|совсем|слишком|немного|чуть|почти|ещё|еще|всё|все|"
        u"снова|опять|теперь|сейчас|тут|здесь|там|дома|сегодня|вчера|раньше|давно|больше|меньше|"
        u"лишь|только|наконец|сразу|вдруг|случайно|невольно|нечаянно|впервые|искренне|глубоко|"
        u"сильно|страшно|ужасно|безумно|слегка|немножко|тебя|тебе|тобой|его|ему|её|ей|их|им|нам|нас|"
        u"это|этого|этому|всё\\s+равно|на\\s+самом\\s+деле|по\\s+тебе|с\\s+тобой|к\\s+тебе|о\\s+тебе|"
        u"для\\s+тебя|из-за\\s+тебя|без\\s+тебя|только\\s+что|как\\s+раз|всё\\s+утро|все\\s+утро|к\\s+этому|по\\s+ним)\\s+)"
    )
    _bm_fem_filler_p2 = (
        u"(?:(?:не|же|ведь|бы|уже|просто|тоже|всегда|никогда|даже|действительно|правда|честно|"
        u"наверное|кажется|видимо|очень|так|совсем|слишком|немного|чуть|почти|ещё|еще|всё|все|"
        u"снова|опять|теперь|сейчас|тут|здесь|там|дома|сегодня|вчера|раньше|давно|больше|меньше|"
        u"лишь|только|наконец|сразу|вдруг|случайно|тебя|тебе|тобой|его|ему|её|ей|их|им|нам|нас|"
        u"это|этого|этому|была|могла|должна|сама|одна)\\s+)"
    )

    _bm_ya_verb_p1_re = _bm_re.compile(
        u"(\\b[Яя]\\s+" + _bm_fem_filler_p1 + u"{0,5})([А-Яа-яЁё]+)\\b",
        _bm_re.U,
    )
    _bm_ya_verb_p2_re = _bm_re.compile(
        u"(\\b[Яя]\\s+" + _bm_fem_filler_p2 + u"{1,6})([А-Яа-яЁё]+)\\b",
        _bm_re.U,
    )
    _bm_ya_second_re = _bm_re.compile(
        u"(\\b[Яя]\\s+[^.!?;:\\n]{1,55}?(?:,\\s*(?:почему|зачем|как)|\\s+(?:и|но|а))\\s+(?:(?:не|так|уже|просто|даже|совсем|почти|чуть|чуть\\s+не|всё\\s+равно|всё\\s+ещё|очень|сильно)\\s+){0,2})([А-Яа-яЁё]+)\\b",
        _bm_re.U,
    )
    _bm_sorry_1p_re = _bm_re.compile(
        u"(\\b(?:[Пп]рости|[Ии]звини|[Нн]адеюсь),?\\s+(?:если|что|за\\s+то,\\s*что)\\s+(?:(?:не|так|слишком|немного|случайно|тебя|вас|долго)\\s+){0,3})([А-Яа-яЁё]+)\\b",
        _bm_re.U,
    )
    _bm_start_1p_words = (
        u"Был|Пытался|Попытался|Хотел|Думал|Подумал|Скучал|Соскучился|Рад|Уверен|Готов|"
        u"Старался|Постарался|Надеялся|Боялся|Волновался|Переживал|Обещал|Забыл|Устал|"
        u"Ждал|Пришёл|Пришел|Ушёл|Ушел|Мог|Смог|Должен|Сам|Знал|Понял|Решил|Сделал|Сказал|Написал|Приготовил"
    )
    _bm_start_1p_re = _bm_re.compile(
        u"(^|(?:[.!?;:\\n]|\\{w(?:=[0-9.]+)?\\})\\s+)((?:(?:Не|Просто|Так|Очень|Слишком|Чуть\\s+не|Даже\\s+не|Всегда|Никогда|Уже|Тоже|Всё\\s+равно|Честно\\s+говоря,|Наверное,|Кажется,)\\s+){0,2})("
        + _bm_start_1p_words + u"|" + _bm_start_1p_words.lower() + u")\\b",
        _bm_re.U,
    )
    _bm_quote_split_re = _bm_re.compile(u"(\u00ab[^\u00bb]*\u00bb)", _bm_re.U)

    def _bm_feminize_chunk(_seg):
        if not _seg:
            return _seg

        def _repl_ya(_m):
            _head, _w = _m.group(1), _m.group(2)
            if _bm_re.search(u"\\b(?:ты|он|кто|никто|отец|папа|брат|врач|доктор|компьютер|мир|день|клуб|сон|голос)\\b", _head, _bm_re.I | _bm_re.U):
                return _m.group(0)
            _fw = _bm_word_to_fem(_w)
            if _fw is not None:
                return _head + _fw
            return _m.group(0)

        _seg = _bm_ya_verb_p1_re.sub(_repl_ya, _seg)
        _seg = _bm_ya_verb_p2_re.sub(_repl_ya, _seg)

        def _repl_ya2(_m):
            _head, _w = _m.group(1), _m.group(2)
            if _bm_re.search(u"\\b(?:ты|он|мы|вы|они|кто|никто|отец|папа|брат|врач|доктор|дурак|парень|мальчик|человек|день|мир|вечер|сон|голос|выбор|кризис|текст|ветер|дождь|автобус|телефон|компьютер|твой|мой|его|этот|тот)\\b", _head, _bm_re.I | _bm_re.U):
                return _m.group(0)
            _fw = _bm_word_to_fem(_w)
            if _fw is not None:
                return _head + _fw
            return _m.group(0)
        _seg = _bm_ya_second_re.sub(_repl_ya2, _seg)

        def _repl_sorry(_m):
            _head, _w = _m.group(1), _m.group(2)
            if _bm_re.search(u"\\b(?:ты|он|мы|вы|они)\\b", _head, _bm_re.I | _bm_re.U):
                return _m.group(0)
            _fw = _bm_word_to_fem(_w)
            if _fw is not None:
                return _head + _fw
            return _m.group(0)
        _seg = _bm_sorry_1p_re.sub(_repl_sorry, _seg)

        def _repl_start(_m):
            _sep, _mod, _w = _m.group(1), _m.group(2), _m.group(3)
            _tail = _seg[_m.end():]
            _qm = _bm_re.match(u"^[^.!?;:\\n]{0,40}\\?", _tail, _bm_re.U)
            if _qm:
                return _m.group(0)
            if _w.lower() == u"был" and _bm_re.match(u"^\\s+ли\\b", _tail, _bm_re.I | _bm_re.U):
                return _m.group(0)
            if _w.lower() == u"сам" and _bm_re.match(u"^\\s+(?:текст|день|мир|клуб|выбор|смысл|факт|процесс|код|стиль|дом|класс|разговор|момент|вопрос|ответ|сюжет|конец)\\b", _tail, _bm_re.I | _bm_re.U):
                return _m.group(0)
            _fw = _bm_word_to_fem(_w)
            if _fw is not None:
                return _sep + _mod + _fw
            return _m.group(0)
        _seg = _bm_start_1p_re.sub(_repl_start, _seg)

        return _seg

    def _bm_feminize_first_person(_text):
        try:
            if not isinstance(_text, _bm_string_types) or not _text:
                return _text
            _parts = _bm_quote_split_re.split(_text)
            for _i in range(0, len(_parts), 2):
                _parts[_i] = _bm_feminize_chunk(_parts[_i])
            return u"".join(_parts)
        except Exception:
            return _text

    def _bm_is_female_character(_char):
        try:
            if _char is None:
                return False
            _tag = getattr(_char, "image_tag", None)
            if isinstance(_tag, _bm_string_types) and _tag.lower() in ("monika", "sayori", "natsuki", "yuri"):
                return True
            _nm = getattr(_char, "name", None)
            if isinstance(_nm, _bm_string_types):
                _nml = _nm.lower()
                for _tok in _bm_fem_name_tokens:
                    if _tok in _nml:
                        return True
            for _vname in _bm_fem_char_vars:
                if getattr(store, _vname, None) is _char:
                    return True
        except Exception:
            pass
        return False

# Register "russian" as an official Ren'Py language and switch fonts/quotes dynamically on language change.
translate russian python:
    _bm_sync_fonts_now("russian")

translate None python:
    _bm_sync_fonts_now(None)

translate english python:
    _bm_sync_fonts_now("english")

init 999999 python:
    # 1. Text hooks
    try:
        _bm_prev_replace_text_v30 = config.replace_text
    except Exception:
        _bm_prev_replace_text_v30 = None

    def _bm_replace_text_v30(_bm_text):
        try:
            _bm_result = _bm_json_lookup(_bm_text)
            if _bm_result != _bm_text:
                return _bm_result
            if _bm_prev_replace_text_v30 is not None:
                return _bm_prev_replace_text_v30(_bm_text)
        except Exception:
            pass
        return _bm_text

    try:
        config.replace_text = _bm_replace_text_v30
    except Exception:
        pass

    try:
        _bm_prev_say_filter_v30 = config.say_menu_text_filter
    except Exception:
        _bm_prev_say_filter_v30 = None

    def _bm_say_filter_v30(_bm_text):
        try:
            _bm_result = _bm_json_lookup(_bm_text)
            if _bm_result == _bm_text and _bm_prev_say_filter_v30 is not None:
                return _bm_prev_say_filter_v30(_bm_text)
            return _bm_result
        except Exception:
            return _bm_text

    try:
        config.say_menu_text_filter = _bm_say_filter_v30
    except Exception:
        pass

    try:
        if hasattr(config, "say_menu_text_filters"):
            if config.say_menu_text_filters is None:
                config.say_menu_text_filters = []
            if _bm_say_filter_v30 not in config.say_menu_text_filters:
                config.say_menu_text_filters.insert(0, _bm_say_filter_v30)
    except Exception:
        pass

    try:
        config.use_menu_text_filter = True
    except Exception:
        pass

    # 2. Wrap ADVCharacter.__call__ to enforce quote-free Russian dialogue and female 1st-person gender
    try:
        _bm_adv_cls = getattr(store, "ADVCharacter", None)
        if _bm_adv_cls is not None and not getattr(_bm_adv_cls.__call__, "_bm_wrapped_v30", False):
            _bm_orig_adv_call_v30 = _bm_adv_cls.__call__

            def _bm_wrapped_adv_call_v30(self, what, *args, **kwargs):
                try:
                    if _bm_json_translation_is_enabled():
                        _bm_sync_character_quotes(True)
                        if isinstance(what, _bm_string_types) and what:
                            what = _bm_json_lookup(what)
                            if _bm_is_female_character(self):
                                what = _bm_feminize_first_person(what)
                            what = _bm_strip_outer_quotes(what)
                except Exception:
                    pass
                return _bm_orig_adv_call_v30(self, what, *args, **kwargs)

            _bm_wrapped_adv_call_v30._bm_wrapped_v30 = True
            _bm_adv_cls.__call__ = _bm_wrapped_adv_call_v30
    except Exception:
        pass

    # 3. Wrap FileTime so save-slot dates always localize to Russian
    try:
        _bm_orig_file_time_v30 = getattr(store, "FileTime", None)
        if _bm_orig_file_time_v30 is not None and not getattr(_bm_orig_file_time_v30, "_bm_wrapped_v30", False):
            def _bm_wrapped_file_time_v30(*args, **kwargs):
                _res = _bm_orig_file_time_v30(*args, **kwargs)
                try:
                    if _bm_json_translation_is_enabled() and isinstance(_res, _bm_string_types) and _res:
                        _tr = _bm_translate_save_time(_res)
                        if _tr is not None:
                            return _tr
                        _tr2 = _bm_lookup_single(_res)
                        if _tr2 is not None:
                            return _tr2
                except Exception:
                    pass
                return _res

            _bm_wrapped_file_time_v30._bm_wrapped_v30 = True
            store.FileTime = _bm_wrapped_file_time_v30
    except Exception:
        pass

    # 4. Always ask for a new player name when clicking "New Game" from the main menu
    try:
        _bm_orig_finish_name_v30 = getattr(store, "FinishEnterName", None)
        if _bm_orig_finish_name_v30 is not None and not getattr(_bm_orig_finish_name_v30, "_bm_wrapped_v30", False):
            def _bm_wrapped_finish_name_v30(*args, **kwargs):
                try:
                    store._bm_name_prompt_done = True
                except Exception:
                    pass
                return _bm_orig_finish_name_v30(*args, **kwargs)

            _bm_wrapped_finish_name_v30._bm_wrapped_v30 = True
            store.FinishEnterName = _bm_wrapped_finish_name_v30
    except Exception:
        pass

    try:
        _bm_start_cls = getattr(store, "Start", None)
        if _bm_start_cls is not None and not getattr(_bm_start_cls.__call__, "_bm_wrapped_v30", False):
            _bm_orig_start_call_v30 = _bm_start_cls.__call__

            def _bm_finish_new_game_name_v30(_start_action):
                try:
                    _entered = getattr(store, "player", u"")
                    if _entered is None:
                        _entered = u""
                    _entered = _entered.strip()
                    if not _entered:
                        return
                    store.player = _entered
                    persistent.playername = _entered
                    try:
                        renpy.save_persistent()
                    except Exception:
                        pass
                    store._bm_name_prompt_done = True
                    try:
                        renpy.hide_screen("name_input")
                    except Exception:
                        pass
                    _bm_orig_start_call_v30(_start_action)
                except Exception:
                    try:
                        store._bm_name_prompt_done = True
                        renpy.hide_screen("name_input")
                    except Exception:
                        pass
                    _bm_orig_start_call_v30(_start_action)

            def _bm_wrapped_start_call_v30(self):
                try:
                    _is_main_menu = bool(getattr(store, "main_menu", False))
                    _lbl = getattr(self, "label", "start")
                    if (
                        _is_main_menu
                        and _lbl == "start"
                        and not getattr(store, "_bm_name_prompt_done", False)
                        and renpy.has_screen("name_input")
                    ):
                        store.player = u""
                        _msg = u"Пожалуйста, введите ваше имя" if _bm_json_translation_is_enabled() else u"Please enter your name"
                        renpy.show_screen(
                            "name_input",
                            message=_msg,
                            ok_action=Function(_bm_finish_new_game_name_v30, self),
                        )
                        renpy.restart_interaction()
                        return
                except Exception:
                    pass
                return _bm_orig_start_call_v30(self)

            _bm_wrapped_start_call_v30._bm_wrapped_v30 = True
            _bm_start_cls.__call__ = _bm_wrapped_start_call_v30
    except Exception:
        pass

    def _bm_reset_name_prompt_flag():
        try:
            store._bm_name_prompt_done = False
        except Exception:
            pass

    try:
        if hasattr(config, "start_callbacks"):
            if config.start_callbacks is None:
                config.start_callbacks = []
            if _bm_reset_name_prompt_flag not in config.start_callbacks:
                config.start_callbacks.append(_bm_reset_name_prompt_flag)
    except Exception:
        pass

    # 5. Safe change_language & _init_language wrappers
    try:
        _bm_orig_change_language_v30 = renpy.change_language

        def _bm_safe_change_language_v30(_bm_lang, *args, **kwargs):
            for _bm_attempt in range(120):
                try:
                    _res = _bm_orig_change_language_v30(_bm_lang, *args, **kwargs)
                    _bm_sync_fonts_now(_bm_lang)
                    return _res
                except NameError as _bm_ne:
                    _bm_m = _bm_re.search(r"name '([a-zA-Z0-9_]+)' is not defined", str(_bm_ne))
                    if _bm_m and not hasattr(store, _bm_m.group(1)):
                        setattr(store, _bm_m.group(1), _BmDummyPoem())
                        continue
                    raise

        renpy.change_language = _bm_safe_change_language_v30
    except Exception:
        pass

    try:
        _bm_orig_init_language_v30 = getattr(store, "_init_language", None)
        if _bm_orig_init_language_v30 is not None:
            def _bm_wrapped_init_language_v30():
                _res = _bm_orig_init_language_v30()
                _bm_sync_fonts_now()
                return _res

            store._init_language = _bm_wrapped_init_language_v30
    except Exception:
        pass

    try:
        _bm_install_translation_guards()
    except Exception:
        pass

    # 6. Apply Russian once immediately on first launch after installing v30
    def _bm_apply_russian_once(_allow_restart=False):
        try:
            if getattr(persistent, "bm_ru_v30_default_applied", False):
                return
            persistent.bm_ru_v30_default_applied = True
            if _bm_json_translation_is_enabled():
                _bm_sync_fonts_now("russian")
                try:
                    renpy.save_persistent()
                except Exception:
                    pass
                return
            try:
                renpy.change_language("russian")
            except Exception:
                try:
                    renpy.translation.change_language("russian")
                except Exception:
                    pass
            _bm_sync_fonts_now("russian")
            try:
                renpy.save_persistent()
            except Exception:
                pass
            if _allow_restart:
                try:
                    renpy.restart_interaction()
                except Exception:
                    pass
        except Exception:
            pass

    try:
        if hasattr(renpy, "translation") and hasattr(renpy.translation, "init_translation"):
            if not getattr(renpy.translation.init_translation, "_bm_wrapped_v30", False):
                _bm_orig_init_translation_v30 = renpy.translation.init_translation

                def _bm_wrapped_init_translation_v30(*args, **kwargs):
                    _res = _bm_orig_init_translation_v30(*args, **kwargs)
                    _bm_apply_russian_once(_allow_restart=False)
                    _bm_sync_fonts_now()
                    return _res

                _bm_wrapped_init_translation_v30._bm_wrapped_v30 = True
                renpy.translation.init_translation = _bm_wrapped_init_translation_v30
    except Exception:
        pass

    def _bm_v30_first_interact_cb():
        if not getattr(persistent, "bm_ru_v30_default_applied", False):
            _bm_apply_russian_once(_allow_restart=True)
        elif _bm_json_translation_is_enabled():
            _bm_sync_character_quotes(True)

    try:
        if hasattr(config, "interact_callbacks"):
            if config.interact_callbacks is None:
                config.interact_callbacks = []
            if _bm_v30_first_interact_cb not in config.interact_callbacks:
                config.interact_callbacks.append(_bm_v30_first_interact_cb)
    except Exception:
        pass

    _bm_sync_fonts_now()

    # 7. Cyrillic input support (Ren'Py 6.99 / Python 2.7)
    _bm_cyrillic_input_chars = u"АБВГДЕЁЖЗИЙКЛМНОПРСТУФХЦЧШЩЪЫЬЭЮЯабвгдеёжзийклмнопрстуфхцчшщъыьэюя"

    def _bm_add_cyrillic_to_allow(_value):
        if _value is None:
            return None
        try:
            if isinstance(_value, _bm_string_types):
                _out = _value
                for _ch in _bm_cyrillic_input_chars:
                    if _ch not in _out:
                        _out += _ch
                return _out
        except Exception:
            pass
        return _value

    def _bm_remove_cyrillic_from_exclude(_value):
        if _value is None:
            return None
        try:
            if isinstance(_value, _bm_string_types):
                return u"".join([_ch for _ch in _value if _ch not in _bm_cyrillic_input_chars])
        except Exception:
            pass
        return _value

    def _bm_patch_input_callable(_owner, _attr):
        try:
            _orig = getattr(_owner, _attr, None)
            if _orig is None or getattr(_orig, "_bm_cyrillic_input_patch_v30", False):
                return False
            try:
                _arg_names = _bm_inspect.getargspec(_orig).args
            except Exception:
                _arg_names = []
            try:
                _allow_pos = _arg_names.index("allow")
            except Exception:
                _allow_pos = None
            try:
                _exclude_pos = _arg_names.index("exclude")
            except Exception:
                _exclude_pos = None

            def _bm_wrapped_input(*_args, **_kwargs):
                _args = list(_args)
                if "allow" in _kwargs:
                    _kwargs["allow"] = _bm_add_cyrillic_to_allow(_kwargs.get("allow"))
                elif _allow_pos is not None and len(_args) > _allow_pos:
                    _args[_allow_pos] = _bm_add_cyrillic_to_allow(_args[_allow_pos])

                if "exclude" in _kwargs:
                    _kwargs["exclude"] = _bm_remove_cyrillic_from_exclude(_kwargs.get("exclude"))
                elif _exclude_pos is not None and len(_args) > _exclude_pos:
                    _args[_exclude_pos] = _bm_remove_cyrillic_from_exclude(_args[_exclude_pos])

                return _orig(*_args, **_kwargs)

            _bm_wrapped_input._bm_cyrillic_input_patch_v30 = True
            _bm_wrapped_input.__name__ = getattr(_orig, "__name__", "bm_unicode_input")
            setattr(_owner, _attr, _bm_wrapped_input)
            return True
        except Exception:
            return False

    try:
        import inspect as _bm_inspect
        _bm_patch_input_callable(renpy, "input")
        if hasattr(renpy, "exports"):
            _bm_patch_input_callable(renpy.exports, "input")
        _bm_behavior = getattr(getattr(renpy, "display", None), "behavior", None)
        _bm_input_class = getattr(_bm_behavior, "Input", None) if _bm_behavior is not None else None
        if _bm_input_class is not None:
            _bm_patch_input_callable(_bm_input_class, "__init__")
    except Exception:
        pass

    try:
        style.input.font = _bm_ui_regular
        style.input_prompt.font = _bm_ui_regular
    except Exception:
        pass

    # 8. Save-file compatibility patch (remaps old script serials in RollbackLog)
    try:
        if hasattr(renpy, "python") and hasattr(renpy.python, "RollbackLog"):
            _bm_RollbackLog = renpy.python.RollbackLog
            if not getattr(_bm_RollbackLog.unfreeze, "_bm_save_compat_v30", False):
                _bm_orig_unfreeze_v30 = _bm_RollbackLog.unfreeze

                def _bm_build_namemap_index_v30():
                    _exact = {}
                    _by_file = {}
                    _fallback_node = None
                    try:
                        _nm = getattr(renpy.game.script, "namemap", {})
                        if "start" in _nm:
                            _fallback_node = "start"
                        for _k in _nm.iterkeys():
                            if isinstance(_k, tuple) and len(_k) == 3:
                                _fn, _ser, _idx = _k
                                _norm_fn = _fn.replace("\\", "/")
                                _exact[(_norm_fn, _idx)] = _k
                                _by_file.setdefault(_norm_fn, []).append((_idx, _k))
                                if _fallback_node is None:
                                    _fallback_node = _k
                        for _fn in _by_file:
                            _by_file[_fn].sort()
                    except Exception:
                        pass
                    return _exact, _by_file, _fallback_node

                def _bm_remap_node_id_v30(_ident, _nm, _exact, _by_file, _fallback):
                    if _ident in _nm:
                        return _ident
                    if isinstance(_ident, tuple) and len(_ident) == 3:
                        _fn, _ser, _idx = _ident
                        _norm_fn = _fn.replace("\\", "/")
                        if (_norm_fn, _idx) in _exact:
                            return _exact[(_norm_fn, _idx)]
                        _candidates = _by_file.get(_norm_fn)
                        if _candidates:
                            _best_k = _candidates[0][1]
                            _best_dist = abs(_candidates[0][0] - _idx)
                            for _c_idx, _c_k in _candidates:
                                _d = abs(_c_idx - _idx)
                                if _d < _best_dist:
                                    _best_dist = _d
                                    _best_k = _c_k
                            return _best_k
                    return _fallback if _fallback is not None else _ident

                def _bm_safe_unfreeze_v30(self, roots, label=None):
                    try:
                        _nm = getattr(renpy.game.script, "namemap", None)
                        if _nm:
                            _exact, _by_file, _fallback = _bm_build_namemap_index_v30()
                            for _rb in getattr(self, "log", []):
                                _old_id = getattr(_rb, "identifier", None)
                                if _old_id is not None and _old_id not in _nm:
                                    _rb.identifier = _bm_remap_node_id_v30(_old_id, _nm, _exact, _by_file, _fallback)
                            if isinstance(roots, dict):
                                for _ctx in roots.get("contexts", []):
                                    _cur = getattr(_ctx, "current", None)
                                    if _cur is not None and _cur not in _nm:
                                        _ctx.current = _bm_remap_node_id_v30(_cur, _nm, _exact, _by_file, _fallback)
                                    _rstack = getattr(_ctx, "return_stack", None)
                                    if isinstance(_rstack, list):
                                        for _si in range(len(_rstack)):
                                            if _rstack[_si] not in _nm:
                                                _rstack[_si] = _bm_remap_node_id_v30(_rstack[_si], _nm, _exact, _by_file, _fallback)
                    except Exception:
                        pass
                    return _bm_orig_unfreeze_v30(self, roots, label=label)

                _bm_safe_unfreeze_v30._bm_save_compat_v30 = True
                _bm_RollbackLog.unfreeze = _bm_safe_unfreeze_v30
    except Exception:
        pass

    # 9. Fix missing/broken mod images and silence red "Image '...' not found." text permanently
    def _bm_disp_is_broken(_disp, _depth=0):
        if _disp is None or _depth > 6:
            return False
        try:
            _fn = getattr(_disp, "filename", None)
            if isinstance(_fn, _bm_string_types) and _fn:
                if not renpy.loadable(_fn):
                    return True
            _ch = getattr(_disp, "child", None)
            if _ch is not None and _bm_disp_is_broken(_ch, _depth + 1):
                return True
        except Exception:
            pass
        return False

    def _bm_ensure_image_v30(_name_tuple, _candidates):
        try:
            _img_reg = getattr(getattr(renpy, "display", None), "image", None)
            _images_dict = getattr(_img_reg, "images", None)
            if _images_dict is not None and _name_tuple in _images_dict:
                if not _bm_disp_is_broken(_images_dict[_name_tuple]):
                    return
            _resolved = None
            for _c in _candidates:
                try:
                    if renpy.loadable(_c):
                        _resolved = _c
                        break
                except Exception:
                    pass
            _disp = renpy.easy.displayable(_resolved) if _resolved is not None else Null(1, 1)
            try:
                renpy.image(_name_tuple, _disp)
            except Exception:
                pass
            if _images_dict is not None:
                _images_dict[_name_tuple] = _disp
        except Exception:
            pass

    _bm_splash_candidates = (
        "images/bg/splash-glitch2.png",
        "images/bg/splash-glitch.png",
        "mod_assets/splash_glitch2.png",
        "mod_assets/splash_glitch.png",
    )
    for _bm_sg_name in (
        ("splash_glitch",),
        ("splash_glitch2",),
        ("splash_glitch_m",),
        ("splash_glitch_y",),
        ("splash_glitch_s",),
        ("splash_glitch_n",),
        ("splash_glitch_n2",),
    ):
        _bm_ensure_image_v30(_bm_sg_name, _bm_splash_candidates)

    _bm_ensure_image_v30(("exception_bg",), ("images/bg/warning.png", "mod_assets/exception_bg.png"))
    _bm_ensure_image_v30(("fake_exception",), ("images/bg/warning2.png", "mod_assets/fake_exception.png"))
    _bm_ensure_image_v30(("fake_exception2",), ("mod_assets/fake_exception2.png",))

    try:
        _bm_logo_resolved = None
        for _cand_logo in ("mod_assets/logom1.png", "mod_assets/logo.png", "images/logo.png", "gui/logo.png"):
            try:
                if renpy.loadable(_cand_logo):
                    _bm_logo_resolved = _cand_logo
                    break
            except Exception:
                pass
        _bm_logo_disp = renpy.easy.displayable(_bm_logo_resolved) if _bm_logo_resolved is not None else Null(1, 1)
        _bm_img_reg = getattr(getattr(renpy, "display", None), "image", None)
        _bm_images_dict = getattr(_bm_img_reg, "images", None)
        for _logo_key in (
            ("logo",),
            ("logo", "mod_assets/logom1.png"),
            ("logo", "/mod_assets/logom1.png"),
            ("logo", '"/mod_assets/logom1.png"'),
        ):
            try:
                if _bm_images_dict is not None:
                    if _logo_key not in _bm_images_dict or _bm_disp_is_broken(_bm_images_dict[_logo_key]):
                        _bm_images_dict[_logo_key] = _bm_logo_disp
            except Exception:
                pass
    except Exception:
        pass

    try:
        _bm_img_reg = getattr(getattr(renpy, "display", None), "image", None)
        _bm_images_dict = getattr(_bm_img_reg, "images", None)
        if isinstance(_bm_images_dict, dict):
            for _ik, _iv in list(_bm_images_dict.items()):
                if isinstance(_ik, tuple) and _ik and isinstance(_ik[0], _bm_string_types):
                    if _ik[0].startswith(("splash_glitch", "fake_exception", "exception_bg")) and _bm_disp_is_broken(_iv):
                        _bm_images_dict[_ik] = Null(1, 1)
    except Exception:
        pass

    def _bm_missing_image_callback_v30(_name):
        try:
            if isinstance(_name, tuple) and _name and isinstance(_name[0], _bm_string_types):
                if _name[0].startswith("splash_glitch"):
                    for _c in _bm_splash_candidates:
                        try:
                            if renpy.loadable(_c):
                                return renpy.easy.displayable(_c)
                        except Exception:
                            pass
            return Null(1, 1)
        except Exception:
            return Null(1, 1)

    try:
        config.missing_image_callback = _bm_missing_image_callback_v30
    except Exception:
        pass

    # 10. Translate Monika's scripted Easter egg inside traceback.txt (from Death.rpy) when Russian is active
    _bm_tb_easter_egg_pairs = (
        (
            u"Oh jeez...I didn't break anything, did I? Hold on a sec, I can probably fix this...I think...",
            u"Ой, боже... Я ведь ничего не сломала, правда? Подожди секундочку, я, наверное, смогу это починить... вроде бы...",
        ),
        (
            u"Oh jeez... I didn't break anything, did I? Hold on a sec, I can probably fix this... I think...",
            u"Ой, боже... Я ведь ничего не сломала, правда? Подожди секундочку, я, наверное, смогу это починить... вроде бы...",
        ),
        (
            u"Actually, you know what? This would probably be a lot easier if I just deleted her. She's the one who's making this so difficult. Ahaha! Well, here goes nothing.",
            u"Хотя, знаешь что? Наверное, будет гораздо проще, если я просто удалю её. Это ведь из-за неё всё так сложно. Ахаха! Ну, была не была.",
        ),
    )

    try:
        _bm_unicode_type = unicode
    except NameError:
        _bm_unicode_type = str

    def _bm_translate_traceback_text(_text):
        try:
            if not _text or not isinstance(_text, _bm_string_types):
                return _text
            _is_bytes = not isinstance(_text, _bm_unicode_type)
            _u = _text.decode("utf-8", "replace") if _is_bytes else _text
            _changed = False
            for _src, _dst in _bm_tb_easter_egg_pairs:
                if _src in _u:
                    _u = _u.replace(_src, _dst)
                    _changed = True
            if not _changed:
                return _text
            return _u.encode("utf-8") if _is_bytes else _u
        except Exception:
            return _text

    def _bm_patch_traceback_file(_fn=None):
        try:
            if not _bm_json_translation_is_enabled():
                return
            _paths = []
            if isinstance(_fn, _bm_string_types) and _fn:
                _paths.append(_fn)
            try:
                _p_base = os.path.join(os.path.abspath(config.basedir), "traceback.txt")
                if _p_base not in _paths:
                    _paths.append(_p_base)
            except Exception:
                pass
            try:
                _p_root = os.path.join(_bm_root_dir, "traceback.txt")
                if _p_root not in _paths:
                    _paths.append(_p_root)
            except Exception:
                pass
            for _p in _paths:
                if not os.path.isfile(_p):
                    continue
                _f = open(_p, "rb")
                try:
                    _raw = _f.read()
                finally:
                    _f.close()
                _u = _raw.decode("utf-8", "replace")
                _new_u = _bm_translate_traceback_text(_u)
                if _new_u != _u:
                    _wf = open(_p, "wb")
                    try:
                        _wf.write(_new_u.encode("utf-8"))
                    finally:
                        _wf.close()
        except Exception:
            pass

    try:
        _bm_err_mod = getattr(renpy, "error", None)
        if _bm_err_mod is not None and hasattr(_bm_err_mod, "report_exception"):
            if not getattr(_bm_err_mod.report_exception, "_bm_wrapped_v31", False):
                _bm_orig_err_report_v31 = _bm_err_mod.report_exception

                def _bm_wrapped_err_report_v31(*args, **kwargs):
                    _res = _bm_orig_err_report_v31(*args, **kwargs)
                    try:
                        if _bm_json_translation_is_enabled():
                            _tb_fn = None
                            if isinstance(_res, tuple) and len(_res) >= 3:
                                _short, _full, _tb_fn = _res[0], _res[1], _res[2]
                                _bm_patch_traceback_file(_tb_fn)
                                _res = (
                                    _bm_translate_traceback_text(_short),
                                    _bm_translate_traceback_text(_full),
                                ) + _res[2:]
                            else:
                                _bm_patch_traceback_file(None)
                    except Exception:
                        pass
                    return _res

                _bm_wrapped_err_report_v31._bm_wrapped_v31 = True
                _bm_err_mod.report_exception = _bm_wrapped_err_report_v31
    except Exception:
        pass

    try:
        _bm_disp_err_mod = getattr(getattr(renpy, "display", None), "error", None)
        if _bm_disp_err_mod is not None and hasattr(_bm_disp_err_mod, "report_exception"):
            if not getattr(_bm_disp_err_mod.report_exception, "_bm_wrapped_v31", False):
                _bm_orig_disp_report_v31 = _bm_disp_err_mod.report_exception

                def _bm_wrapped_disp_report_v31(_short, _full, _traceback_fn, *args, **kwargs):
                    try:
                        if _bm_json_translation_is_enabled():
                            _bm_patch_traceback_file(_traceback_fn)
                            _short = _bm_translate_traceback_text(_short)
                            _full = _bm_translate_traceback_text(_full)
                    except Exception:
                        pass
                    return _bm_orig_disp_report_v31(_short, _full, _traceback_fn, *args, **kwargs)

                _bm_wrapped_disp_report_v31._bm_wrapped_v31 = True
                _bm_disp_err_mod.report_exception = _bm_wrapped_disp_report_v31
    except Exception:
        pass

    try:
        if hasattr(config, "quit_callbacks"):
            if config.quit_callbacks is None:
                config.quit_callbacks = []
            if _bm_patch_traceback_file not in config.quit_callbacks:
                config.quit_callbacks.append(_bm_patch_traceback_file)
    except Exception:
        pass

# Native Preferences screen override with Russian added directly alongside Turkish and English.
init offset = 999

screen preferences():

    tag menu

    if renpy.mobile:
        $ cols = 2
    else:
        $ cols = 4

    use game_menu(_bm_pref_tr("settings"), scroll="viewport"):

        vbox:
            xoffset 50

            hbox:
                box_wrap True

                if renpy.variant("pc"):

                    vbox:
                        style_prefix "radio"
                        label _bm_pref_tr("display")
                        textbutton _bm_pref_tr("windowed") action Preference("display", "window")
                        textbutton _bm_pref_tr("fullscreen") action Preference("display", "fullscreen")

                vbox:
                    style_prefix "check"
                    label _bm_pref_tr("skip")
                    textbutton _bm_pref_tr("unseen_text") action Preference("skip", "toggle")
                    textbutton _bm_pref_tr("after_choices") action Preference("after choices", "toggle")

                vbox:
                    style_prefix "radio"
                    label _bm_pref_tr("language")
                    textbutton _bm_pref_tr("turkish") action Language(None)
                    textbutton _bm_pref_tr("english") action Language("english")
                    textbutton _bm_pref_tr("russian"):
                        action Language("russian")
                        text_font _bm_ru_btn_font()

            null height (4 * gui.pref_spacing)

            hbox:
                style_prefix "slider"
                box_wrap True

                vbox:

                    label _bm_pref_tr("text_speed")
                    bar value FieldValue(_preferences, "text_cps", range=180, max_is_zero=False, style="slider", offset=20)

                    label _bm_pref_tr("auto_forward")
                    bar value Preference("auto-forward time")

                vbox:

                    if config.has_music:
                        label _bm_pref_tr("music_volume")

                        hbox:
                            bar value Preference("music volume")

                    if config.has_sound:

                        label _bm_pref_tr("sound_volume")

                        hbox:
                            bar value Preference("sound volume")

                            if config.sample_sound:
                                textbutton _bm_pref_tr("test") action Play("sound", config.sample_sound)

                    if config.has_voice:
                        label _bm_pref_tr("voice_volume")

                        hbox:
                            bar value Preference("voice volume")

                            if config.sample_voice:
                                textbutton _bm_pref_tr("test") action Play("voice", config.sample_voice)

                    if config.has_music or config.has_sound or config.has_voice:
                        null height gui.pref_spacing

                        textbutton _bm_pref_tr("mute_all"):
                            action Preference("all mute", "toggle")
                            style "mute_all_button"

init offset = 0

# Native Ren'Py string translations for Russian (dates, months, weekdays, confirm dialogs, UI)
translate russian strings:

    old "{#weekday}Monday"
    new "Понедельник"

    old "{#weekday}Tuesday"
    new "Вторник"

    old "{#weekday}Wednesday"
    new "Среда"

    old "{#weekday}Thursday"
    new "Четверг"

    old "{#weekday}Friday"
    new "Пятница"

    old "{#weekday}Saturday"
    new "Суббота"

    old "{#weekday}Sunday"
    new "Воскресенье"

    old "{#weekday_short}Mon"
    new "Пн"

    old "{#weekday_short}Tue"
    new "Вт"

    old "{#weekday_short}Wed"
    new "Ср"

    old "{#weekday_short}Thu"
    new "Чт"

    old "{#weekday_short}Fri"
    new "Пт"

    old "{#weekday_short}Sat"
    new "Сб"

    old "{#weekday_short}Sun"
    new "Вс"

    old "{#month}January"
    new "января"

    old "{#month}February"
    new "февраля"

    old "{#month}March"
    new "марта"

    old "{#month}April"
    new "апреля"

    old "{#month}May"
    new "мая"

    old "{#month}June"
    new "июня"

    old "{#month}July"
    new "июля"

    old "{#month}August"
    new "августа"

    old "{#month}September"
    new "сентября"

    old "{#month}October"
    new "октября"

    old "{#month}November"
    new "ноября"

    old "{#month}December"
    new "декабря"

    old "{#month_short}Jan"
    new "янв"

    old "{#month_short}Feb"
    new "фев"

    old "{#month_short}Mar"
    new "мар"

    old "{#month_short}Apr"
    new "апр"

    old "{#month_short}May"
    new "мая"

    old "{#month_short}Jun"
    new "июн"

    old "{#month_short}Jul"
    new "июл"

    old "{#month_short}Aug"
    new "авг"

    old "{#month_short}Sep"
    new "сен"

    old "{#month_short}Oct"
    new "окт"

    old "{#month_short}Nov"
    new "ноя"

    old "{#month_short}Dec"
    new "дек"

    old "{#file_time}%A, %B %d %Y, %H:%M"
    new "{#file_time}%A, %d %B %Y г., %H:%M"

    old "%b %d, %H:%M"
    new "%d %b, %H:%M"

    old "Loading will lose unsaved progress.\nAre you sure you want to do this?"
    new "Загрузка приведёт к потере несохранённого прогресса.\nВы уверены, что хотите продолжить?"

    old "Are you sure you want to return to the main menu?\nThis will lose unsaved progress."
    new "Вы уверены, что хотите вернуться в главное меню?\nНесохранённый прогресс будет потерян."

    old "Are you sure you want to overwrite your save?"
    new "Вы уверены, что хотите перезаписать это сохранение?"

    old "Are you sure you want to delete this save?"
    new "Вы уверены, что хотите удалить это сохранение?"

    old "Are you sure you want to quit?"
    new "Вы уверены, что хотите выйти?"

    old "Are you sure you want to quit?\n(The game will be saved automatically.)"
    new "Вы уверены, что хотите выйти?\n(Игра будет сохранена автоматически.)"

    old "Are you sure?"
    new "Вы уверены?"

    old "Are you sure you want to end the replay?"
    new "Вы уверены, что хотите завершить повтор?"

    old "Are you sure you want to begin skipping?"
    new "Вы уверены, что хотите начать перемотку?"

    old "Are you sure you want to skip to the next choice?"
    new "Вы уверены, что хотите перемотать до следующего выбора?"

    old "Are you sure you want to skip unseen dialogue to the next choice?"
    new "Вы уверены, что хотите перемотать непрочитанные диалоги до следующего выбора?"

    old "Quick save complete."
    new "Быстрое сохранение выполнено."

    old "Saved screenshot as %s."
    new "Скриншот сохранён как %s."

    old "Automatic saves"
    new "Автосохранения"

    old "Quick saves"
    new "Быстрые сохранения"

    old "Page {}"
    new "Страница {}"

    old "empty slot"
    new "Пустой слот"

    old "Empty Slot"
    new "Пустой слот"

    old "Empty Slot."
    new "Пустой слот."

    old "Yes"
    new "Да"

    old "No"
    new "Нет"

    old "OK"
    new "ОК"

    old "Cancel"
    new "Отмена"

    old "Proceed"
    new "Продолжить"

    old "Return"
    new "Назад"

    old "Skip Mode"
    new "Режим перемотки"

    old "Skipping"
    new "Перемотка"

    old "Previous"
    new "Назад"

    old "< Previous"
    new "< Назад"

    old "Next"
    new "Далее"

    old "Next >"
    new "Далее >"

    old "The dialogue history is empty."
    new "История диалогов пуста."

    old "Story"
    new "Сюжет"

    old "Graphics"
    new "Графика"

    old "Programmer"
    new "Программирование"

    old "Music"
    new "Музыка"

    old "Discord server"
    new "Discord-сервер"

    old "Hakkında"
    new "Об игре"

    old "Disabled"
    new "Отключено"

    old "Left"
    new "Слева"

    old "Right"
    new "Справа"

    old "This program contains free software under a number of licenses, including the MIT License and GNU Lesser General Public License. A complete list of software, including links to full source code, can be found {a=https://www.renpy.org/l/license}here{/a}."
    new "Эта программа содержит свободное ПО, распространяемое под рядом лицензий, включая MIT License и GNU Lesser General Public License. Полный список программ и ссылки на исходный код доступны {a=https://www.renpy.org/l/license}здесь{/a}."

    old "\n{color=#cfc}✔ predicted image (good){/color}\n{color=#fcc}✘ unpredicted image (bad){/color}\n{color=#fff}Drag to move.{/color}"
    new "\n{color=#cfc}✔ предзагруженное изображение (хорошо){/color}\n{color=#fcc}✘ непредзагруженное изображение (плохо){/color}\n{color=#fff}Перетащите для перемещения.{/color}"

    old "Size"
    new "Размер"

    old "Style"
    new "Стиль"

    old "Location"
    new "Расположение"

    old "a"
    new "А"

    old "prev"
    new "назад"

    old "slideshow"
    new "слайд-шоу"

    old "Gamepad"
    new "Геймпад"

    old "Enable"
    new "Включить"

    old "Calibrate"
    new "Калибровка"

    old "Restart"
    new "Перезапуск"

    old "Open"
    new "Открыть"

    old "Copy"
    new "Копировать"

    old "Rollback"
    new "Откат"

    old "Ignore"
    new "Игнорировать"

    old "Reload"
    new "Перезагрузить"

    old "Console"
    new "Консоль"
