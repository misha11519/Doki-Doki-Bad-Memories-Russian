# -*- coding: utf-8 -*-

init 999998 python:
    def _bm_pick_cyrillic_font(candidates, fallback="DejaVuSans.ttf"):
        for _cand in candidates:
            try:
                if renpy.loadable(_cand):
                    return _cand
            except Exception:
                pass
        return fallback

    _bm_ui_regular = _bm_pick_cyrillic_font(
        ["fonts/ru_ui.ttf", "gui/font/ru_ui.ttf", "DejaVuSans.ttf"],
        "DejaVuSans.ttf",
    )
    _bm_ui_bold = _bm_pick_cyrillic_font(
        ["fonts/ru_bold.ttf", "gui/font/ru_bold.ttf", "fonts/ru_ui.ttf", "DejaVuSans.ttf"],
        _bm_ui_regular,
    )
    _bm_handwriting = _bm_pick_cyrillic_font(
        ["fonts/ru_hand.ttf", "gui/font/ru_hand.ttf", "fonts/ru_ui.ttf", "DejaVuSans.ttf"],
        _bm_ui_regular,
    )

    _bm_orig_gui_fonts = {}
    for _fn_attr in (
        "default_font", "text_font", "interface_text_font", "label_text_font",
        "name_text_font", "button_text_font", "choice_button_text_font", "notify_text_font",
    ):
        try:
            if hasattr(gui, _fn_attr):
                _bm_orig_gui_fonts[_fn_attr] = getattr(gui, _fn_attr)
        except Exception:
            pass

    try:
        _bm_orig_style_default_font = style.default.font
    except Exception:
        _bm_orig_style_default_font = None

    try:
        _bm_orig_input_font = style.input.font
    except Exception:
        _bm_orig_input_font = None
    try:
        _bm_orig_input_prompt_font = style.input_prompt.font
    except Exception:
        _bm_orig_input_prompt_font = None

    try:
        _bm_orig_font_map = dict(getattr(config, "font_replacement_map", None) or {})
    except Exception:
        _bm_orig_font_map = {}

    _bm_ru_font_map = dict(_bm_orig_font_map)
    try:
        _bm_known_fonts = set([
            "gui/font/Aller_Rg.ttf",
            "gui/font/Aller_Bd.ttf",
            "gui/font/Aller_It.ttf",
            "gui/font/Aller_BdIt.ttf",
            "gui/font/RifficFree-Bold.ttf",
            "gui/font/Halogen.ttf",
            "gui/font/VerilySerifMono.otf",
            "gui/font/F25_Bank_Printer.ttf",
            "gui/font/m1.ttf",
            "gui/font/s1.ttf",
            "gui/font/n1.ttf",
            "gui/font/y1.ttf",
            "gui/font/y2.ttf",
            "gui/font/y3.ttf",
            "Aller_Rg.ttf",
            "Aller_Bd.ttf",
            "RifficFree-Bold.ttf",
            "Halogen.ttf",
        ])

        try:
            for _rf in renpy.list_files():
                _rfl = _rf.lower()
                if (_rfl.endswith(".ttf") or _rfl.endswith(".otf")) and "ru_" not in _rfl and "dejavu" not in _rfl:
                    _bm_known_fonts.add(_rf)
        except Exception:
            pass

        for _orig_font in _bm_known_fonts:
            _low = _orig_font.lower()
            if "riffic" in _low or "bd" in _low or "bold" in _low:
                _target_reg = _bm_ui_bold
                _use_bold_flag = (_bm_ui_bold == "DejaVuSans.ttf")
            elif any(_h in _low for _h in ("m1.ttf", "s1.ttf", "n1.ttf", "y1.ttf", "y2.ttf", "y3.ttf", "halogen")):
                _target_reg = _bm_handwriting
                _use_bold_flag = False
            else:
                _target_reg = _bm_ui_regular
                _use_bold_flag = False

            for _b in (False, True):
                for _it in (False, True):
                    _eff_font = _bm_ui_bold if (_b and _bm_ui_bold != "DejaVuSans.ttf") else _target_reg
                    _eff_b = True if (_b and _eff_font == "DejaVuSans.ttf") else _use_bold_flag
                    _bm_ru_font_map[(_orig_font, _b, _it)] = (_eff_font, _eff_b, _it)
    except Exception:
        pass

    _bm_fonts_currently_ru = None

    def _bm_sync_cyrillic_fonts(_enable_ru):
        global _bm_fonts_currently_ru
        _enable_ru = bool(_enable_ru)
        if _bm_fonts_currently_ru is _enable_ru:
            return
        _bm_fonts_currently_ru = _enable_ru

        if _enable_ru:
            try:
                gui.default_font = _bm_ui_regular
                gui.text_font = _bm_ui_regular
                gui.interface_text_font = _bm_ui_regular
                gui.label_text_font = _bm_ui_bold
                gui.name_text_font = _bm_ui_bold
                gui.button_text_font = _bm_ui_bold
                gui.choice_button_text_font = _bm_ui_regular
                gui.notify_text_font = _bm_ui_regular
            except Exception:
                pass
            try:
                style.default.font = _bm_ui_regular
            except Exception:
                pass
            try:
                style.input.font = _bm_ui_regular
                style.input_prompt.font = _bm_ui_regular
            except Exception:
                pass
            try:
                config.font_replacement_map = dict(_bm_ru_font_map)
            except Exception:
                pass
        else:
            for _k, _v in _bm_orig_gui_fonts.items():
                try:
                    setattr(gui, _k, _v)
                except Exception:
                    pass
            try:
                if _bm_orig_style_default_font is not None:
                    style.default.font = _bm_orig_style_default_font
            except Exception:
                pass
            try:
                if _bm_orig_input_font is not None:
                    style.input.font = _bm_orig_input_font
                if _bm_orig_input_prompt_font is not None:
                    style.input_prompt.font = _bm_orig_input_prompt_font
            except Exception:
                pass
            try:
                config.font_replacement_map = dict(_bm_orig_font_map)
            except Exception:
                pass

        try:
            renpy.style.rebuild()
        except Exception:
            pass
