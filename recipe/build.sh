#!/usr/bin/env bash
set -euxo pipefail

# Use the active toolchain rather than the compiler baked into yosys-config.
cat > eqy-yosys-config <<'EOF'
#!/usr/bin/env bash
set -euo pipefail
if [[ "$1" == --build ]]; then
    output=$2
    shift 2
    set -- --exec "$CXX" --cxxflags --ldflags -o "$output" -shared "$@" --libs
fi
exec "$PREFIX/bin/yosys-config" "$@"
EOF
chmod +x eqy-yosys-config
make -j"${CPU_COUNT:-2}" PREFIX="$PREFIX" YOSYS_CONFIG=./eqy-yosys-config install
