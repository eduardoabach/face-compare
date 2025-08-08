FROM python:3.9-slim

WORKDIR /app

# Preparar SO com dependencias
RUN apt-get update \
	&& apt-get install -y --no-install-recommends \
		gcc \
		libc-dev \
	&& apt-get autoremove -y
RUN pip install --upgrade pip

# Criar user para nao utilizar root
RUN adduser --system --group application

# Instalar requisitos do software no python
COPY src/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Mover arquivos
COPY src/ .

# Verify uwsgi.ini exists
RUN ls -larth /app/

# Usuario com menos permissoes entra em uso
RUN chown -R application:application /app/ && chmod -R 775 /app/
USER application

# Executar
EXPOSE 5000
CMD ["uwsgi", "--ini", "/app/app/uwsgi.ini"]