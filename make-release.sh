#!/bin/bash

RELEASE_DIR="release"
ARCHIVE_NAME="Medieval City Generator"

################################################################################

set -e # Quit on error
cd -- "$(dirname -- "$(readlink -f -- "${BASH_SOURCE[0]}")")" >/dev/null

################################################################################

rm -rf "$RELEASE_DIR/$ARCHIVE_NAME"
rm -f "$RELEASE_DIR/$ARCHIVE_NAME.zip"

mkdir -p "$RELEASE_DIR/$ARCHIVE_NAME"

pushd "src"
	git clean -Xdf
popd

# Edit this to add more files to the release
cp -r -t "$RELEASE_DIR/$ARCHIVE_NAME" "src" "README.md" "requirements.txt"

pushd "$RELEASE_DIR/$ARCHIVE_NAME/src"
	# Edit this to remove more source files from the release
	rm -rf "misc" "unittests" "buildHouse.py" "structure_test.py"
popd

cd "$RELEASE_DIR"
zip -r "$ARCHIVE_NAME.zip" "$ARCHIVE_NAME"
