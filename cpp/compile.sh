#!/bin/bash

# Script para compilar en bash
# NOTA: Esto solo funciona si ejecutas desde Windows PowerShell o cmd.exe que tengan vcvars configuradas

cd "$(dirname "$0")"

echo "========================================="
echo " LightControl C++ Direct Compilation"
echo "========================================="
echo

# Llamar al batch directamente desde bash
cmd.exe /c compile_direct.bat
