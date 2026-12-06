.PHONY: all build go rust clean test install

all: build

build: go rust

go:
	cd go/scanner && go build -o scanner .

rust:
	cd rust/parser && cargo build --release && cp target/release/parser ./parser

test:
	cd py && python -m pytest -q || true

clean:
	rm -f go/scanner/scanner rust/parser/parser
	cd rust/parser && cargo clean

install:
	ln -sf "$(PWD)/bin/secplat" "$$HOME/.local/bin/secplat" 2>/dev/null || \
	  echo "add $(PWD)/bin to PATH"
