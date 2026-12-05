.PHONY: clasificar generar-boletines enviar-boletines informe base-datos certificados certificados-drive certificados-curso certificados-hotmart reset-pass reset-forms todo

PYTHON ?= python3
CLUB := $(dir $(abspath $(lastword $(MAKEFILE_LIST))))
BIN  := $(CLUB)bin
BOLETINES := $(CLUB)personal/boletines

base-datos:
	$(PYTHON) $(BIN)/build_database.py

clasificar:
	$(PYTHON) $(BIN)/clasificar_miembros.py

# HTML por persona + personal/boletines/enviar-todos.py
generar-boletines:
	$(PYTHON) $(BIN)/generar_boletines.py

enviar-boletines:
	@if [ ! -f "$(BOLETINES)/enviar-todos.py" ]; then \
		echo "No hay script de envío. Primero: make generar-boletines"; \
		exit 1; \
	fi
	$(PYTHON) $(BOLETINES)/enviar-todos.py

informe:
	$(PYTHON) $(BIN)/generar_informe.py

certificados:
	$(PYTHON) $(BIN)/organizar_certificados.py

certificados-drive:
	$(PYTHON) $(BIN)/enlazar_certificados.py

# Lista y escribe el HTML. No envía. Para mandar: python3 bin/enviar_certificados_curso.py --enviar
certificados-correo:
	$(PYTHON) $(BIN)/enviar_certificados_curso.py $(if $(CURSO),--curso $(CURSO),)

certificados-curso:
	@if [ -z "$(EXCEL)" ]; then \
		echo "Uso: make certificados-curso EXCEL=\"ruta/al/archivo.xlsx\""; \
		exit 1; \
	fi
	$(PYTHON) $(BIN)/actualizar_certificados.py "$(EXCEL)"

certificados-hotmart:
	$(PYTHON) $(BIN)/generar_certificados_hotmart.py

reset-pass:
	$(PYTHON) $(CLUB)client/reset_passwords.py

reset-forms:
	$(PYTHON) $(CLUB)client/reset_forms.py

todo: base-datos clasificar informe generar-boletines
