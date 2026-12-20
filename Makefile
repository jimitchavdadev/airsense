.PHONY: up down test-backend test-frontend test-e2e lint-lines

up:
	docker compose up --build -d

down:
	docker compose down

test-backend:
	cd backend && .venv/bin/pytest --cov=app --cov-report=term-missing

test-frontend:
	cd frontend && npm test

test-e2e:
	cd frontend && npx playwright test

lint-lines:
	@python3 -c "import pathlib,sys; bad=[f'{p}:{len(p.read_text().splitlines())}' for p in pathlib.Path('.').rglob('*') if p.is_file() and p.suffix in {'.py','.ts','.tsx','.sql','.yml','.yaml','.json','.css','.html'} and p.name != 'package-lock.json' and not any(x in p.parts for x in {'node_modules','.venv','dist','.git','playwright-report','test-results'}) and len(p.read_text().splitlines())>200]; print('\n'.join(bad) if bad else 'OK: all source/config files <= 200 lines'); sys.exit(1 if bad else 0)"
