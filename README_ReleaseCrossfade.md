# Hauptwerk Release Crossfade Updater

## Overview

This toolset allows you to update `ReleaseCrossfadeLengthMs` values in Hauptwerk organ XML files based on each pipe's fundamental frequency using logarithmic interpolation. This eliminates the need to export to SQLite, run queries, and re-import.

## Features

- ✅ **Direct XML processing** - No SQLite export/import required
- ✅ **Frequency-based calculations** - Uses the same logarithmic interpolation as the SQL approach
- ✅ **FLUE vs REED differentiation** - Different crossfade ranges for different rank types
- ✅ **Dry-run mode** - Preview changes before applying them
- ✅ **Customizable parameters** - Override default crossfade ranges
- ✅ **Batch processing** - Process multiple organ files easily

## Files

- **`update_release_crossfade.py`** - Python script that does the actual XML processing
- **`update_crossfades.sh`** - Bash wrapper for easy command-line use
- **`hauptwerk-dev.sqlite3-query`** - Original SQLite approach (for reference)

## Quick Start

### Basic Usage

```bash
# Update an organ file
./update_crossfades.sh OpusThree.Organ_Hauptwerk_xml

# Preview changes without modifying the file
./update_crossfades.sh --dry-run OpusThree.Organ_Hauptwerk_xml

# Verbose output showing all changes
./update_crossfades.sh -v OpusThree.Organ_Hauptwerk_xml
```

### Using Python Script Directly

```bash
# Basic usage
python3 update_release_crossfade.py OpusThree.Organ_Hauptwerk_xml

# With custom settings
python3 update_release_crossfade.py --min-flue 5 --max-flue 40 OpusThree.Organ_Hauptwerk_xml

# Help
python3 update_release_crossfade.py --help
```

## Configuration

### Default Settings

**FLUE Ranks:**
- High frequency (16384 Hz): 3ms
- Low frequency (8 Hz): 35ms
- Interpolated logarithmically between these points

**REED Ranks:**
- High frequency (16384 Hz): 10ms  
- Low frequency (8 Hz): 40ms
- Interpolated logarithmically between these points

### Rank Type Detection

- Ranks with "FLUE" or "Flue" in the name → FLUE settings
- Ranks with "REED" or "Reed" in the name → REED settings
- All other ranks → FLUE settings (default)

### Reference Behavior for 8' FLUE Rank

Based on the standard 8' FLUE configuration:

| Frequency | Note | Crossfade Time |
|-----------|------|----------------|
| 8 Hz | Theoretical 64' | 35ms (max) |
| 65 Hz | 8' C1 | ~26ms |
| 130 Hz | 8' C2 | ~23ms |
| 260 Hz | 8' C3 | ~19ms |
| 520 Hz | 8' C4 | ~15ms |
| 1046 Hz | 8' C5 | ~11ms |
| 16384 Hz | Theoretical 1/128' | 3ms (min) |

## Customization

### Override Default Values

```bash
# Custom FLUE range
./update_crossfades.sh --min-flue 5 --max-flue 40 MyOrgan.Organ_Hauptwerk_xml

# Custom REED range
./update_crossfades.sh --min-reed 12 --max-reed 45 MyOrgan.Organ_Hauptwerk_xml

# Both
./update_crossfades.sh --min-flue 5 --max-flue 40 --min-reed 12 --max-reed 45 MyOrgan.Organ_Hauptwerk_xml
```

### Edit Configuration in Python Script

If you want to permanently change defaults, edit the `Config` class in `update_release_crossfade.py`:

```python
class Config:
    MIN_FREQ_HZ_REFERENCE = 8.0
    MAX_FREQ_HZ_REFERENCE = 16384.0
    
    MIN_CROSSFADE_MS_FLUE = 3   # Your custom value
    MAX_CROSSFADE_MS_FLUE = 35  # Your custom value
    
    MIN_CROSSFADE_MS_REED = 10  # Your custom value
    MAX_CROSSFADE_MS_REED = 40  # Your custom value
```

## Batch Processing

### Process All Organs in Current Directory

```bash
# Dry run on all organs
for file in *.Organ_Hauptwerk_xml; do
    ./update_crossfades.sh --dry-run "$file"
done

# Actually update all organs
for file in *.Organ_Hauptwerk_xml; do
    ./update_crossfades.sh "$file"
done
```

### Process All Organs Recursively

```bash
# Find and process all organ XML files
find . -name "*.Organ_Hauptwerk_xml" -exec ./update_crossfades.sh {} \;

# Dry run
find . -name "*.Organ_Hauptwerk_xml" -exec ./update_crossfades.sh --dry-run {} \;
```

## How It Works

### The Algorithm

1. **Parse XML** - Load the organ definition file
2. **Build mappings:**
   - Ranks: RankID → Name
   - Pipes: PipeID → (RankID, MIDI note, pitch)
   - Layers: LayerID → PipeID
3. **For each release sample:**
   - Navigate: LayerID → PipeID → RankID → Rank name
   - Calculate frequency: `261.63 × 2^((MIDI - 60) / 12) × (RankBasePitch / 8)`
   - Determine rank type (FLUE/REED) from name
   - Calculate crossfade using logarithmic interpolation
   - Update the `ReleaseCrossfadeLengthMs` value
4. **Write back** - Save the modified XML

### Logarithmic Interpolation Formula

```
crossfade = maxMs - (maxMs - minMs) × (ln(freq) - ln(minFreq)) / (ln(maxFreq) - ln(minFreq))
```

Where:
- `freq` = pipe's fundamental frequency
- `minFreq` = 8 Hz (gets maxMs)
- `maxFreq` = 16384 Hz (gets minMs)
- `minMs`, `maxMs` = configured min/max crossfade times

## Comparison: XML vs SQLite Approach

### XML Approach (This Tool)

✅ **Pros:**
- No export/import cycle
- Faster workflow
- Single command execution
- Easy to automate
- Preserves all XML formatting
- Works with version control

❌ **Cons:**
- Requires Python
- Less flexible for complex queries

### SQLite Approach (Original)

✅ **Pros:**
- Powerful SQL queries
- Can run complex analyses
- Familiar to SQL users
- Can use database tools

❌ **Cons:**
- Requires export/import cycle
- Multiple steps
- Potential for data loss if export/import fails
- Slower workflow

## Requirements

- Python 3.6 or higher (built-in `xml.etree.ElementTree`)
- Bash shell (for `.sh` wrapper script)
- macOS, Linux, or Windows with WSL/Git Bash

## Backup Recommendation

**Always backup your organ files before running this tool!**

```bash
# Create a backup
cp OpusThree.Organ_Hauptwerk_xml OpusThree.Organ_Hauptwerk_xml.backup

# Or use version control
git commit -am "Backup before crossfade update"
```

## Troubleshooting

### "Permission denied" error

Make scripts executable:
```bash
chmod +x update_crossfades.sh update_release_crossfade.py
```

### "python3: command not found"

Install Python 3:
- macOS: `brew install python3`
- Ubuntu/Debian: `sudo apt install python3`
- Download from: https://www.python.org/downloads/

### "Invalid XML" error

Ensure your organ file is valid XML. Hauptwerk should generate valid XML, but if you've manually edited it, check for syntax errors.

### Unexpected results

1. Run with `--dry-run --verbose` to see what changes would be made
2. Check rank names - ensure FLUE/REED ranks are named correctly
3. Verify MIDI note numbers and pitch values in your organ file

## Examples

### Example 1: Standard Update

```bash
$ ./update_crossfades.sh OpusThree.Organ_Hauptwerk_xml

Configuration:
  FLUE ranks: 3ms to 35ms
  REED ranks: 10ms to 40ms
  Frequency range: 8.0Hz to 16384.0Hz

Processing: OpusThree.Organ_Hauptwerk_xml
✓ File updated successfully

Statistics:
  Total release samples: 582
  Updated: 554
  Unchanged: 28
  Errors: 0

✓ Operation completed successfully
```

### Example 2: Dry Run with Verbose

```bash
$ ./update_crossfades.sh --dry-run -v OpusThree.Organ_Hauptwerk_xml

...
  LayerID 548 (Great: Principal 8, MIDI 36, 65.4Hz): 20ms -> 26ms
  LayerID 549 (Great: Principal 8, MIDI 37, 69.3Hz): 20ms -> 26ms
  LayerID 550 (Great: Principal 8, MIDI 38, 73.4Hz): 20ms -> 26ms
...
```

### Example 3: Custom Settings

```bash
$ ./update_crossfades.sh --min-flue 5 --max-flue 40 --min-reed 15 --max-reed 50 MyOrgan.Organ_Hauptwerk_xml

Configuration:
  FLUE ranks: 5ms to 40ms
  REED ranks: 15ms to 50ms
  ...
```

## Technical Details

### XML Structure

The script navigates the following Hauptwerk XML structure:

```
Rank (has Name, RankID)
  ↓
Pipe_SoundEngine01 (has PipeID, RankID, NormalMIDINoteNumber, Pitch_Tempered_RankBasePitch64ftHarmonicNum)
  ↓
Pipe_SoundEngine01_Layer (has LayerID, PipeID)
  ↓
Pipe_SoundEngine01_ReleaseSample (has LayerID, ReleaseCrossfadeLengthMs)
```

### Frequency Calculation

Frequency is calculated using equal temperament:

```
freq = 261.63 × 2^((midiNote - 60) / 12) × (rankBasePitch / 8.0)
```

Where:
- `261.63` Hz = middle C (C4, MIDI note 60)
- `midiNote` = MIDI note number of the pipe
- `rankBasePitch` = Pitch_Tempered_RankBasePitch64ftHarmonicNum (typically 8 for 8' rank, 16 for 16', etc.)

## License

This tool is provided as-is for use with Hauptwerk organ files. No warranty is provided.

## Support

For questions or issues:
1. Check this README
2. Review the verbose output with `--dry-run -v`
3. Examine the Python script source code for detailed comments

---

**Last Updated:** February 11, 2026
