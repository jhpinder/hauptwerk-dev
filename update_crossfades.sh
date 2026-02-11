#!/bin/bash
#
# update_crossfades.sh - Update ReleaseCrossfadeLengthMs in Hauptwerk organ XML files
#
# This script wraps the Python tool for easy command-line use.
# It can process individual files or multiple files in a directory.
#
# Usage:
#   ./update_crossfades.sh [OPTIONS] <xml_file>
#   ./update_crossfades.sh --help

set -e  # Exit on error

# Get the directory where this script is located
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PYTHON_SCRIPT="$SCRIPT_DIR/update_release_crossfade.py"

# Color output (if terminal supports it)
if [ -t 1 ]; then
    RED='\033[0;31m'
    GREEN='\033[0;32m'
    YELLOW='\033[1;33m'
    BLUE='\033[0;34m'
    NC='\033[0m' # No Color
else
    RED=''
    GREEN=''
    YELLOW=''
    BLUE=''
    NC=''
fi

# Check if Python script exists
if [ ! -f "$PYTHON_SCRIPT" ]; then
    echo -e "${RED}Error: Python script not found at $PYTHON_SCRIPT${NC}" >&2
    exit 1
fi

# Make Python script executable if it isn't already
if [ ! -x "$PYTHON_SCRIPT" ]; then
    chmod +x "$PYTHON_SCRIPT"
fi

# Function to print usage
usage() {
    cat << EOF
${GREEN}Hauptwerk Release Crossfade Updater${NC}

Updates ReleaseCrossfadeLengthMs values in Hauptwerk organ XML files based on
fundamental frequency using logarithmic interpolation.

${YELLOW}Usage:${NC}
  $(basename "$0") [OPTIONS] <xml_file>

${YELLOW}Options:${NC}
  --dry-run              Preview changes without modifying files
  -v, --verbose          Print detailed information about changes
  --min-flue <ms>        Minimum crossfade for FLUE ranks (default: 3)
  --max-flue <ms>        Maximum crossfade for FLUE ranks (default: 35)
  --min-reed <ms>        Minimum crossfade for REED ranks (default: 10)
  --max-reed <ms>        Maximum crossfade for REED ranks (default: 40)
  -h, --help             Show this help message

${YELLOW}Examples:${NC}
  # Update a single organ file
  $(basename "$0") OpusThree.Organ_Hauptwerk_xml

  # Preview changes without modifying
  $(basename "$0") --dry-run OpusThree.Organ_Hauptwerk_xml

  # Verbose output with custom settings
  $(basename "$0") -v --min-flue 5 --max-flue 40 MyOrgan.Organ_Hauptwerk_xml

  # Batch process multiple files
  find . -name "*.Organ_Hauptwerk_xml" -exec $(basename "$0") {} \;

${YELLOW}Configuration:${NC}
  FLUE ranks: 3ms (high freq) → 35ms (low freq)
  REED ranks: 10ms (high freq) → 40ms (low freq)
  Frequency range: 8 Hz → 16384 Hz

${BLUE}Note:${NC} Always backup your organ files before running this script!

EOF
}

# Check for help flag
if [ "$1" == "-h" ] || [ "$1" == "--help" ] || [ $# -eq 0 ]; then
    usage
    exit 0
fi

# Check if python3 is available
if ! command -v python3 &> /dev/null; then
    echo -e "${RED}Error: python3 is required but not found in PATH${NC}" >&2
    exit 1
fi

# Run the Python script with all arguments
echo -e "${BLUE}╔════════════════════════════════════════════════════════════════╗${NC}"
echo -e "${BLUE}║   Hauptwerk Release Crossfade Updater                         ║${NC}"
echo -e "${BLUE}╚════════════════════════════════════════════════════════════════╝${NC}"
echo ""

python3 "$PYTHON_SCRIPT" "$@"
EXIT_CODE=$?

echo ""
if [ $EXIT_CODE -eq 0 ]; then
    echo -e "${GREEN}✓ Operation completed successfully${NC}"
else
    echo -e "${RED}✗ Operation failed with exit code $EXIT_CODE${NC}" >&2
fi

exit $EXIT_CODE
