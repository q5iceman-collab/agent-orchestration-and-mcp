#!/bin/sh
# Mac or Linux: make the test folder ~/mcp-demo/sort-me with sample files.
# Run from this folder:  sh make-test-folder.sh
dest="$HOME/mcp-demo/sort-me"
mkdir -p "$dest"
cp "$(dirname "$0")"/sort-me/* "$dest"/
ls "$dest"
