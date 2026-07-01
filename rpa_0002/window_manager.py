"""M1 — WindowManager: detección y maximización de ventanas X2Go y ERP legacy."""
from __future__ import annotations

import json
import time
from pathlib import Path
from typing import Any, Optional

try:
    import pyautogui
except ImportError:
    pyautogui = None  # type: ignore[assignment]

try:
    import pygetwindow
except ImportError:
    pygetwindow = None  # type: ignore[assignment]

try:
    import pytesseract
except ImportError:
    pytesseract = None  # type: ignore[assignment]

try:
    from PIL import Image  # noqa: F401
except ImportError:
    Image = None  # type: ignore[assignment]

from .audit import AuditLogger


class WindowManager:
    """Gestiona visibilidad y maximización de la ventana X2Go y el ERP legacy interno.

    Carga toda la configuración desde un JSON externo; nunca hardcodea valores.
    No implementa lógica de negocio del ERP.
    """

    def __init__(self, config_path: Path, logger: AuditLogger) -> None:
        """Carga configuración desde *config_path* y guarda referencia al logger.

        Args:
            config_path: Ruta al JSON de configuración (ej. assets/ventana1_00.json).
            logger: Instancia de AuditLogger para registrar todos los eventos.
        """
        self._logger = logger

        with config_path.open(encoding="utf-8") as fh:
            cfg: dict[str, Any] = json.load(fh)

        x2go = cfg["x2go_window"]
        self._title_prefix: str = x2go["title_prefix"]

        erp = cfg["erp_window"]
        self._text_anchor: str = erp["text_anchor"]
        self._image_anchor: str = erp["image_anchor"]
        self._image_anchor_confidence: float = erp["image_anchor_confidence"]
        self._maximize_button_offset_x: int = erp["maximize_button_offset_x"]
        self._maximize_button_offset_y: int = erp["maximize_button_offset_y"]
        self._title_offset_x_from_anchor: int = erp["title_offset_x_from_anchor"]

        mouse = cfg["mouse"]
        self._double_click_interval: float = mouse["double_click_interval"]

        timing = cfg["timing"]
        self._delay_between_actions: float = timing["delay_between_actions"]
        self._after_maximize_delay: float = timing["after_maximize_delay"]
        self._after_restore_delay: float = timing["after_restore_delay"]

        ocr = cfg["ocr"]
        self._ocr_lang: str = ocr["lang"]
        self._ocr_psm: int = ocr["psm"]
        self._region_height_ratio: float = ocr["region_height_ratio"]

        self._x2go_win: Any = None
        self._anchor_pos: Any = None

    # ------------------------------------------------------------------
    # Método público principal
    # ------------------------------------------------------------------

    def preparar_ventana(self) -> bool:
        """Ejecuta las 5 fases en orden secuencial.

        Fases críticas (un False detiene la ejecución): 1, 3.
        Fases no críticas (un False genera advertencia pero continúa): 2, 4, 5.

        Returns:
            True si el ERP quedó maximizado y verificado; False si falló una fase crítica.
        """
        if not self._fase1_detectar_x2go():
            return False

        if not self._fase2_maximizar_x2go():
            self._logger.event(
                "ADVERTENCIA_FASE2_FALLIDA",
                "No se pudo maximizar la ventana X2Go; se continúa igualmente.",
            )

        if not self._fase3_detectar_erp():
            return False

        if not self._fase4_maximizar_erp():
            self._logger.event(
                "ADVERTENCIA_FASE4_FALLIDA",
                "No se pudo maximizar el ERP; se continúa igualmente.",
            )

        if not self._fase5_verificar():
            self._logger.event(
                "ADVERTENCIA_FASE5_FALLIDA",
                "Verificación final no confirmó el ERP listo; se continúa igualmente.",
            )

        return True

    # ------------------------------------------------------------------
    # Fases internas
    # ------------------------------------------------------------------

    def _fase1_detectar_x2go(self) -> bool:
        """Fase 1 — Detecta la ventana X2Go en Windows por prefijo de título.

        Escenarios:
            A: visible en primer plano → asigna y retorna True.
            B: tapada por otras ventanas → activa y retorna True.
            C: minimizada → restaura, activa y retorna True.
            D: no encontrada → loguea error y retorna False.

        Returns:
            True si la ventana fue encontrada y activada; False si no existe.
        """
        try:
            todas = pygetwindow.getAllWindows()
            candidatas = [w for w in todas if w.title.startswith(self._title_prefix)]

            if not candidatas:
                self._logger.event(
                    "ERROR_X2GO_NO_ENCONTRADA",
                    f"Ninguna ventana con prefijo '{self._title_prefix}' fue encontrada.",
                    {"title_prefix": self._title_prefix},
                )
                return False

            win = candidatas[0]

            if win.isMinimized:
                # Escenario C
                win.restore()
                time.sleep(self._after_restore_delay)
                win.activate()
                time.sleep(self._delay_between_actions)
            else:
                # Escenarios A y B: activate() es inocuo si ya está al frente
                win.activate()
                time.sleep(self._after_restore_delay)

            self._x2go_win = win
            self._logger.event(
                "X2GO_DETECTADA",
                f"Ventana X2Go encontrada: '{win.title}'",
                {"titulo": win.title},
            )
            return True

        except Exception as exc:
            self._logger.event(
                "ERROR_FASE1_EXCEPCION",
                f"Excepción en fase 1: {exc}",
                {"excepcion": str(exc)},
            )
            return False

    def _fase2_maximizar_x2go(self) -> bool:
        """Fase 2 — Maximiza la ventana X2Go con doble clic en la barra de título.

        Calcula el centro horizontal de la barra de título dinámicamente.

        Returns:
            True si el doble clic fue enviado sin errores; False en caso de excepción.
        """
        try:
            cx: int = int(self._x2go_win.left + self._x2go_win.width // 2)
            cy: int = int(self._x2go_win.top + 15)

            time.sleep(self._delay_between_actions)
            pyautogui.doubleClick(cx, cy, interval=self._double_click_interval)
            time.sleep(self._after_maximize_delay)

            self._logger.event(
                "X2GO_MAXIMIZADA",
                "Doble clic enviado en barra de título de X2Go.",
                {"cx": cx, "cy": cy},
            )
            return True

        except Exception as exc:
            self._logger.event(
                "ERROR_FASE2_EXCEPCION",
                f"Excepción en fase 2: {exc}",
                {"excepcion": str(exc)},
            )
            return False

    def _fase3_detectar_erp(self) -> bool:
        """Fase 3 — Detecta el ERP legacy con doble anclaje: OCR + template matching.

        Captura la región superior de la pantalla y aplica OCR para buscar el texto
        de anclaje. Luego intenta localizar la imagen de anclaje con un delay previo
        para dar tiempo a que la ventana interior reposicione tras la maximización de
        X2Go. Si el primer intento falla, espera after_maximize_delay y lo reintenta
        una vez más.

        Política de resultado:
            · Ambos confirman  → ERP_DOBLE_ANCLAJE_OK      → True
            · Solo texto       → ERP_ANCLAJE_PARCIAL_TEXTO  → True (advertencia)
            · Solo imagen      → ERP_ANCLAJE_PARCIAL_IMAGEN → True (advertencia)
            · Ninguno          → ERROR_ERP_NO_DETECTADO     → False

        Returns:
            True si al menos un anclaje confirma; False si ninguno lo hace.
        """
        try:
            screen_w, screen_h = pyautogui.size()
            altura: int = int(screen_h * self._region_height_ratio)
            region = (0, 0, screen_w, altura)

            imagen = pyautogui.screenshot(region=region)
            texto: str = pytesseract.image_to_string(
                imagen, lang=self._ocr_lang, config=f"--psm {self._ocr_psm}"
            )
            texto_encontrado: bool = self._text_anchor.upper() in texto.upper()

            # Delay para que la ventana interior reposicione tras maximizar X2Go.
            time.sleep(self._after_maximize_delay)
            try:
                resultado_anclaje = pyautogui.locateOnScreen(
                    self._image_anchor, confidence=self._image_anchor_confidence
                )
            except Exception:
                resultado_anclaje = None

            # Segundo intento si el primero no encontró la imagen.
            if resultado_anclaje is None:
                self._logger.event(
                    "TEMPLATE_MATCHING_REINTENTO",
                    "Primer intento de template matching falló; reintentando tras delay.",
                    {"image_anchor": self._image_anchor},
                )
                time.sleep(self._after_maximize_delay)
                try:
                    resultado_anclaje = pyautogui.locateOnScreen(
                        self._image_anchor, confidence=self._image_anchor_confidence
                    )
                except Exception:
                    resultado_anclaje = None

            self._anchor_pos = resultado_anclaje
            imagen_encontrada: bool = resultado_anclaje is not None

            if texto_encontrado and imagen_encontrada:
                self._logger.event(
                    "ERP_DOBLE_ANCLAJE_OK",
                    "Ambos anclajes (texto e imagen) confirmaron el ERP.",
                )
                return True

            if texto_encontrado:
                self._logger.event(
                    "ERP_ANCLAJE_PARCIAL_TEXTO",
                    "Solo el anclaje textual confirmó el ERP; imagen no encontrada.",
                    {"text_anchor": self._text_anchor},
                )
                return True

            if imagen_encontrada:
                self._logger.event(
                    "ERP_ANCLAJE_PARCIAL_IMAGEN",
                    "Solo el anclaje de imagen confirmó el ERP; texto no encontrado.",
                    {"image_anchor": self._image_anchor},
                )
                return True

            self._logger.event(
                "ERROR_ERP_NO_DETECTADO",
                "Ningún anclaje (texto ni imagen) detectó el ERP legacy.",
                {
                    "text_anchor": self._text_anchor,
                    "image_anchor": self._image_anchor,
                    "ocr_texto": texto[:200],
                },
            )
            return False

        except Exception as exc:
            self._logger.event(
                "ERROR_FASE3_EXCEPCION",
                f"Excepción en fase 3: {exc}",
                {"excepcion": str(exc)},
            )
            return False

    def _fase4_maximizar_erp(self) -> bool:
        """Fase 4 — Maximiza el ERP legacy con doble clic en el título de su ventana.

        El título de la ventana interior está en la misma línea Y que el círculo azul
        de anclaje, desplazado title_offset_x_from_anchor píxeles a la derecha del
        centro del anclaje. Si no hay posición de anclaje (llegamos solo por OCR),
        loguea advertencia y retorna True sin hacer clic.

        Returns:
            True si se envió el doble clic o si no había coordenadas de anclaje; False en excepción.
        """
        try:
            if self._anchor_pos is None:
                self._logger.event(
                    "ADVERTENCIA_SIN_COORDS_ANCLAJE",
                    "No hay posición de anclaje de imagen; se omite maximización del ERP.",
                )
                return True

            centro_anclaje_x: int = int(
                self._anchor_pos.left + self._anchor_pos.width // 2
            )
            centro_anclaje_y: int = int(
                self._anchor_pos.top + self._anchor_pos.height // 2
            )
            titulo_x: int = int(centro_anclaje_x + self._title_offset_x_from_anchor)
            titulo_y: int = int(centro_anclaje_y)

            time.sleep(self._delay_between_actions)
            pyautogui.doubleClick(titulo_x, titulo_y, interval=self._double_click_interval)
            time.sleep(self._delay_between_actions)

            self._logger.event(
                "ERP_MAXIMIZADO",
                "Doble clic enviado en el título de la ventana ERP para maximizar.",
                {"titulo_x": titulo_x, "titulo_y": titulo_y},
            )
            return True

        except Exception as exc:
            self._logger.event(
                "ERROR_FASE4_EXCEPCION",
                f"Excepción en fase 4: {exc}",
                {"excepcion": str(exc)},
            )
            return False

    def _fase5_verificar(self) -> bool:
        """Fase 5 — Verificación final: confirma que el ERP está visible y listo.

        Repite la captura OCR de la región superior para asegurar que el texto
        de anclaje sigue presente tras las maximizaciones.

        Returns:
            True si el texto de anclaje se confirma; False si no aparece o hay excepción.
        """
        try:
            screen_w, screen_h = pyautogui.size()
            altura: int = int(screen_h * self._region_height_ratio)
            region = (0, 0, screen_w, altura)

            imagen = pyautogui.screenshot(region=region)
            texto: str = pytesseract.image_to_string(
                imagen, lang=self._ocr_lang, config=f"--psm {self._ocr_psm}"
            )
            confirmado: bool = self._text_anchor.upper() in texto.upper()

            if confirmado:
                self._logger.event(
                    "VENTANA_LISTA_PARA_OPERAR",
                    "Verificación final exitosa: ERP visible y texto de anclaje confirmado.",
                    {"text_anchor": self._text_anchor},
                )
                return True

            self._logger.event(
                "ADVERTENCIA_VERIFICACION_FINAL_FALLIDA",
                "El texto de anclaje no fue encontrado en la verificación final.",
                {"text_anchor": self._text_anchor, "ocr_texto": texto[:200]},
            )
            return False

        except Exception as exc:
            self._logger.event(
                "ERROR_FASE5_EXCEPCION",
                f"Excepción en fase 5: {exc}",
                {"excepcion": str(exc)},
            )
            return False
