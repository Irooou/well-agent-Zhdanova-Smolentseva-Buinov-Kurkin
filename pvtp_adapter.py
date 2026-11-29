"""Адаптер PVTP через OpenServer (COM PX32.OpenServer.1).

Рабочая схема (проверена на PVTP 13.0):
  GetValue/SetValue — чтение и запись тегов
  DoCommand         — команды (открыть файл, запустить расчёт)
  GetErrorDescription(code) — расшифровка кода ошибки от DoCommand
Проверку записи делаем чтением назад, чтобы не зависеть от GetLastError.
"""

from win32com.client import Dispatch


class OpenServerError(Exception):
    def __init__(self, message: str, code: int | None = None):
        super().__init__(message)
        self.code = code



class PVTpAdapter:
    """Управление PVTP: открыть модель, задать CCE, получить таблицу."""

    def __init__(self):
        self.server = Dispatch("PX32.OpenServer.1")

    # --- низкий уровень ---------------------------------------------------

    def cmd(self, command: str) -> None:
        result = self.server.DoCommand(command)
        if result != 0:
            try:
                desc = self.server.GetErrorDescription(result)
            except Exception:
                desc = "(описание недоступно)"
            raise OpenServerError(
                f"Команда '{command}' -> код {result}: {desc}",
                code=result,
            )


    def get(self, tag: str):
        value = self.server.GetValue(tag)
        if isinstance(value, str):
            text = value.strip()
            if text.upper().startswith("@ERROR"):
                raise OpenServerError(f"GetValue '{tag}' вернул ошибку: {text!r}")
        return self._to_float(value)

    def set(self, tag: str, value) -> None:
        """Запись тега + проверка чтением назад."""
        self.server.SetValue(tag, str(value))
        try:
            back = self.get(tag)
        except OpenServerError:
            raise OpenServerError(f"SetValue '{tag}' = {value}: тег не читается назад")
        if isinstance(back, (int, float)) and isinstance(
            self._to_float(value), (int, float)
        ):
            if abs(back - float(value)) > max(1e-3, abs(float(value)) * 1e-4):
                raise OpenServerError(
                    f"SetValue '{tag}': записали {value}, прочитали {back}"
                )

    @staticmethod
    def _to_float(value):
        try:
            return float(value)
        except (TypeError, ValueError):
            return value

    # --- модель -----------------------------------------------------------

    def open_model(self, path: str) -> None:
        """Открывает файл .pvi. Путь не должен содержать пробелов!

        Если START не удался (код 22 — лицензия занята/недоступна),
        считаем, что PVTP уже запущен вручную, и работаем с ним.
        """
        result = self.server.DoCommand("PVT.START()")
        if result in (0, 22):
            if result == 22:
                print("START: код 22 — работаем с уже запущенным PVTP")
        else:
            desc = self.server.GetErrorDescription(result)
            raise OpenServerError(f"Команда 'PVT.START()' -> код {result}: {desc}")

        self.cmd(f'PVT.OPENFILE("{path}")')
        self.cmd(f'PVT.SETACTIVEFILE("{path}")')
        self.cmd("PVT.UPDATEDISPLAY")


    def get_model_info(self) -> dict:
        info = {
            "method": self.get("PVT.OPTIONS.METHOD"),
            "eos_type": self.get("PVT.OPTIONS.EOSTYPE"),
        }
        info["stream_name"] = self.get("PVT.STREAMBASE[0].STREAMNAME[0]")
        info["num_components"] = int(self.get("PVT.STREAMBASE[0].NUMCOMPONENTS"))
        info["res_temp"] = self.get("PVT.STREAMBASE[0].RESTEMP")
        info["ref_press"] = self.get("PVT.STREAMBASE[0].REFPRESS")
        info["components"] = []
        for i in range(info["num_components"]):
            info["components"].append({
                "name": self.get(f"PVT.STREAMBASE[0].COMPONENT[{i}]"),
                "mole_fraction": self.get(f"PVT.STREAMBASE[0].COMPOSITION[{i}]"),
            })
        return info

    # --- CCE ---------------------------------------------------------------

    def set_raw(self, tag: str, value) -> None:
        """Запись тега без проверки чтением назад (для тегов-настроек)."""
        self.server.SetValue(tag, str(value))

    def run_cce_auto(
        self,
        min_temp: float,
        max_temp: float,
        num_temps: int,
        min_press: float,
        max_press: float,
        num_press: int,
        volume_shifts: dict[int, float] | None = None,
    ) -> tuple[list[dict], list[tuple]]:
        """CCE в AUTO-режиме. volume_shifts: {индекс компоненты: новый shift}."""

        stream = 0
        prefix = f"PVT.CALCUL[{stream}]"

        self.cmd("PVT.COPYSTREAMBASE_TO_STREAMRUN")

        # Shift'ы пишем ПОСЛЕ копирования — иначе их сотрёт копия базы.
        if volume_shifts:
            for i, value in volume_shifts.items():
                self.set(
                    f"PVT.STREAMRUN[{stream}].VOLSHIFTS[{i}]",
                    value,
                )

        self.set_raw(f"PVT.STREAMRUN[{stream}].RUNTEMP", min_temp)

        # 1. Настройки давления насыщения по диапазону температур
        #    (подтверждены Ctrl+правым кликом в GUI v13.0).
        self.set_raw(f"{prefix}.CALC_PSAT_MIN_TEMP", min_temp)
        self.set_raw(f"{prefix}.CALC_PSAT_MAX_TEMP", max_temp)
        self.set_raw(f"{prefix}.CALC_PSAT_NO_VALUES", num_temps)

        # 2. Давление насыщения по диапазону температур (готовит данные для CCE).
        self.cmd(f"PVT.RANGED_PSAT[{stream}]")

        # 3. Настройки CCE — имена тегов из макроса Petex.
        self.set_raw(f"{prefix}.CALC_CCE_MODE", "AUTO")
        self.set_raw(f"{prefix}.CALC_CCETEMPVALUES", num_temps)
        self.set_raw(f"{prefix}.CALC_CCE_MIN_TEMP", min_temp)
        self.set_raw(f"{prefix}.CALC_CCE_MAX_TEMP", max_temp)
        self.set_raw(f"{prefix}.CALC_CCE_MIN_PRESS", min_press)
        self.set_raw(f"{prefix}.CALC_CCE_MAX_PRESS", max_press)
        self.set_raw(f"{prefix}.CALC_CCEPRESSVALUES", num_press)

        # 4. CCE (в макросе Petex вызывается дважды).
        self.cmd(f"PVT.CCE[{stream}]")
        self.cmd(f"PVT.CCE[{stream}]")

        return self.read_results(stream)




    def read_results(self, stream: int = 0) -> tuple[list[dict], list[tuple]]:
        """Читает таблицу результатов последнего расчёта."""
        prefix = f"PVT.CALCUL[{stream}]"
        n_rows = int(self.get(f"{prefix}.CALC_NUM_RESULTS"))
        n_cols = int(self.get("PVT.CALC_COLUMN_TOTAL"))
        names = [self.get(f"PVT.CALC_COLUMN_NAME[{i}]") for i in range(n_cols)]
        units = [self.get(f"PVT.CALC_COLUMN_UNIT[{i}]") for i in range(n_cols)]
        rows = []
        for r in range(n_rows):
            rows.append({
                names[c]: self.get(f"{prefix}.CALC_COLUMN_VALUE[{r}][{c}]")
                for c in range(n_cols)
            })
        return rows, list(zip(names, units))

    # --- PSAT --------------------------------------------------------------

    def run_psat(self, temp_f: float) -> float:
        """Давление насыщения при заданной температуре (deg F) -> psig."""
        stream = 0
        self.set(f"PVT.STREAMRUN[{stream}].RUNTEMP", temp_f)
        self.cmd(f"PVT.SINGLE_PSAT[{stream}]")
        return self.get(f"PVT.STREAMRUN[{stream}].RUNPRESS")
