# ╔═══════════════════════════════════════════════════════════════════════════╗
# ║                                                                           ║
# ║     HAUPTWERK RELEASE CROSSFADE UPDATER - QUICK REFERENCE                ║
# ║                                                                           ║
# ╚═══════════════════════════════════════════════════════════════════════════╝

# ─────────────────────────────────────────────────────────────────────────────
#  BASIC COMMANDS
# ─────────────────────────────────────────────────────────────────────────────

# Update an organ file
./update_crossfades.sh OpusThree.Organ_Hauptwerk_xml

# Preview changes (doesn't modify file)
./update_crossfades.sh --dry-run OpusThree.Organ_Hauptwerk_xml

# Show detailed changes
./update_crossfades.sh --dry-run --verbose OpusThree.Organ_Hauptwerk_xml

# Get help
./update_crossfades.sh --help

# ─────────────────────────────────────────────────────────────────────────────
#  CUSTOM SETTINGS
# ─────────────────────────────────────────────────────────────────────────────

# Custom FLUE crossfade range (5ms to 40ms)
./update_crossfades.sh --min-flue 5 --max-flue 40 OpusThree.Organ_Hauptwerk_xml

# Custom REED crossfade range (12ms to 45ms)
./update_crossfades.sh --min-reed 12 --max-reed 45 OpusThree.Organ_Hauptwerk_xml

# Both FLUE and REED custom ranges
./update_crossfades.sh --min-flue 5 --max-flue 40 --min-reed 12 --max-reed 45 MyOrgan.Organ_Hauptwerk_xml

# ─────────────────────────────────────────────────────────────────────────────
#  BATCH PROCESSING
# ─────────────────────────────────────────────────────────────────────────────

# Process all organs in current directory (dry run)
for f in *.Organ_Hauptwerk_xml; do ./update_crossfades.sh --dry-run "$f"; done

# Process all organs in current directory (real)
for f in *.Organ_Hauptwerk_xml; do ./update_crossfades.sh "$f"; done

# Find and process all organs recursively
find . -name "*.Organ_Hauptwerk_xml" -exec ./update_crossfades.sh {} \;

# ─────────────────────────────────────────────────────────────────────────────
#  BACKUP & RESTORE
# ─────────────────────────────────────────────────────────────────────────────

# Create backup before update
cp OpusThree.Organ_Hauptwerk_xml OpusThree.Organ_Hauptwerk_xml.backup

# Create timestamped backup
cp OpusThree.Organ_Hauptwerk_xml "OpusThree.Organ_Hauptwerk_xml.$(date +%Y%m%d_%H%M%S).backup"

# Restore from backup
cp OpusThree.Organ_Hauptwerk_xml.backup OpusThree.Organ_Hauptwerk_xml

# ─────────────────────────────────────────────────────────────────────────────
#  USING PYTHON DIRECTLY
# ─────────────────────────────────────────────────────────────────────────────

# Basic usage
python3 update_release_crossfade.py OpusThree.Organ_Hauptwerk_xml

# With options
python3 update_release_crossfade.py --dry-run -v --min-flue 5 --max-flue 40 OpusThree.Organ_Hauptwerk_xml

# Get Python help
python3 update_release_crossfade.py --help

# ─────────────────────────────────────────────────────────────────────────────
#  DEFAULT CONFIGURATION
# ─────────────────────────────────────────────────────────────────────────────

# FLUE ranks: 3ms (high freq, 16384 Hz) → 35ms (low freq, 8 Hz)
# REED ranks: 10ms (high freq, 16384 Hz) → 40ms (low freq, 8 Hz)
# Algorithm: Logarithmic interpolation based on fundamental frequency

# ─────────────────────────────────────────────────────────────────────────────
#  TYPICAL WORKFLOW
# ─────────────────────────────────────────────────────────────────────────────

# 1. Backup
cp MyOrgan.Organ_Hauptwerk_xml MyOrgan.Organ_Hauptwerk_xml.backup

# 2. Preview
./update_crossfades.sh --dry-run --verbose MyOrgan.Organ_Hauptwerk_xml

# 3. Apply
./update_crossfades.sh MyOrgan.Organ_Hauptwerk_xml

# 4. Test in Hauptwerk

# 5. If successful, keep changes. If not, restore:
# cp MyOrgan.Organ_Hauptwerk_xml.backup MyOrgan.Organ_Hauptwerk_xml

# ─────────────────────────────────────────────────────────────────────────────
#  REFERENCE: CROSSFADE TIMES FOR 8' FLUE RANK (DEFAULT CONFIG)
# ─────────────────────────────────────────────────────────────────────────────

# Frequency  |  Note         |  Crossfade
# ───────────┼───────────────┼────────────
#     8 Hz   |  (64' C)      |  35ms (max)
#    65 Hz   |  8' C1        |  ~26ms
#   130 Hz   |  8' C2        |  ~23ms
#   260 Hz   |  8' C3        |  ~19ms
#   520 Hz   |  8' C4        |  ~15ms
#  1046 Hz   |  8' C5        |  ~11ms
# 16384 Hz   |  (1/128' top) |   3ms (min)

# ─────────────────────────────────────────────────────────────────────────────
#  TROUBLESHOOTING
# ─────────────────────────────────────────────────────────────────────────────

# Make scripts executable
chmod +x update_crossfades.sh update_release_crossfade.py

# Check Python version
python3 --version

# Verify XML file exists
ls -lh OpusThree.Organ_Hauptwerk_xml

# Test XML parsing (should show no errors)
python3 -c "import xml.etree.ElementTree as ET; ET.parse('OpusThree.Organ_Hauptwerk_xml')"

# ─────────────────────────────────────────────────────────────────────────────
#  INTEGRATION IDEAS
# ─────────────────────────────────────────────────────────────────────────────

# Add to git pre-commit hook
# Add to Makefile for organ build process
# Create alias in .bashrc or .zshrc:
#   alias update-crossfades='/path/to/update_crossfades.sh'

# ═══════════════════════════════════════════════════════════════════════════
#  For detailed documentation, see: README_ReleaseCrossfade.md
# ═══════════════════════════════════════════════════════════════════════════
