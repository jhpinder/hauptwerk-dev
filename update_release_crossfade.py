#!/usr/bin/env python3
"""
Update ReleaseCrossfadeLengthMs in Hauptwerk organ XML files based on fundamental frequency.

This script processes .Organ_Hauptwerk_xml files directly without requiring SQLite export/import.
It calculates the fundamental frequency of each pipe and applies logarithmic interpolation
to determine appropriate release crossfade times.
"""

import xml.etree.ElementTree as ET
import math
import sys
from typing import Dict, Tuple
import argparse


# ============================================================================
# CONFIGURATION VARIABLES
# ============================================================================
class Config:
    """Configuration for crossfade calculations."""
    
    # Reference frequencies for logarithmic scaling (absolute, not per-rank)
    MIN_FREQ_HZ_REFERENCE = 8.0      # 8 Hz = gets MaxCrossfadeMs
    MAX_FREQ_HZ_REFERENCE = 16384.0   # 2^14 Hz = gets MinCrossfadeMs
    
    # FLUE rank crossfade times (in milliseconds)
    MIN_CROSSFADE_MS_FLUE = 3   # Applied at 16384 Hz
    MAX_CROSSFADE_MS_FLUE = 35  # Applied at 8 Hz
    
    # REED rank crossfade times (in milliseconds)
    MIN_CROSSFADE_MS_REED = 10
    MAX_CROSSFADE_MS_REED = 40


def calculate_frequency(midi_note: int, rank_base_pitch: float) -> float:
    """
    Calculate the fundamental frequency of a pipe.
    
    Formula: 261.63 * 2^((midi_note - 60) / 12) * (rank_base_pitch / 8.0)
    
    Args:
        midi_note: MIDI note number
        rank_base_pitch: Pitch_Tempered_RankBasePitch64ftHarmonicNum value
        
    Returns:
        Frequency in Hz
    """
    return 261.63 * math.pow(2, (midi_note - 60.0) / 12.0) * (rank_base_pitch / 8.0)


def calculate_crossfade_ms(freq_hz: float, rank_name: str, config: Config) -> int:
    """
    Calculate ReleaseCrossfadeLengthMs using logarithmic interpolation.
    
    Args:
        freq_hz: Fundamental frequency in Hz
        rank_name: Name of the rank (used to determine FLUE vs REED)
        config: Configuration object with min/max values
        
    Returns:
        Crossfade length in milliseconds (integer)
    """
    # Determine if this is a FLUE or REED rank
    rank_name_upper = rank_name.upper()
    is_reed = 'REED' in rank_name_upper
    is_flue = 'FLUE' in rank_name_upper or not is_reed  # Default to FLUE
    
    if is_flue:
        min_ms = config.MIN_CROSSFADE_MS_FLUE
        max_ms = config.MAX_CROSSFADE_MS_FLUE
    else:  # REED
        min_ms = config.MIN_CROSSFADE_MS_REED
        max_ms = config.MAX_CROSSFADE_MS_REED
    
    # Logarithmic interpolation
    # formula: MaxMs - (MaxMs - MinMs) * (ln(freq) - ln(MinFreq)) / (ln(MaxFreq) - ln(MinFreq))
    ln_freq = math.log(freq_hz)
    ln_min_freq = math.log(config.MIN_FREQ_HZ_REFERENCE)
    ln_max_freq = math.log(config.MAX_FREQ_HZ_REFERENCE)
    
    denominator = ln_max_freq - ln_min_freq
    if denominator == 0:
        return max_ms
    
    crossfade = max_ms - (max_ms - min_ms) * (ln_freq - ln_min_freq) / denominator
    
    # Clamp to valid range
    crossfade = max(min_ms, min(max_ms, crossfade))
    
    return int(round(crossfade))


def process_organ_xml(xml_path: str, config: Config, dry_run: bool = False, verbose: bool = False) -> Dict[str, int]:
    """
    Process a Hauptwerk organ XML file and update ReleaseCrossfadeLengthMs values.
    
    Args:
        xml_path: Path to the .Organ_Hauptwerk_xml file
        config: Configuration object
        dry_run: If True, don't write changes back to file
        verbose: If True, print detailed information
        
    Returns:
        Dictionary with statistics about the operation
    """
    print(f"Processing: {xml_path}")
    
    # Parse XML
    tree = ET.parse(xml_path)
    root = tree.getroot()
    
    # Build mappings from the XML structure
    ranks: Dict[int, str] = {}  # RankID -> Name
    pipes: Dict[int, Tuple[int, int, float]] = {}  # PipeID -> (RankID, MIDI, RankBasePitch)
    layers: Dict[int, int] = {}  # LayerID -> PipeID
    
    # Extract Ranks
    for obj_list in root.findall(".//ObjectList[@ObjectType='Rank']"):
        for rank in obj_list.findall("Rank"):
            rank_id = int(rank.find("RankID").text)
            rank_name = rank.find("Name").text
            ranks[rank_id] = rank_name
            if verbose:
                print(f"  Rank {rank_id}: {rank_name}")
    
    # Extract Pipes
    for obj_list in root.findall(".//ObjectList[@ObjectType='Pipe_SoundEngine01']"):
        for pipe in obj_list.findall("Pipe_SoundEngine01"):
            pipe_id = int(pipe.find("PipeID").text)
            rank_id = int(pipe.find("RankID").text)
            midi_note = int(pipe.find("NormalMIDINoteNumber").text)
            rank_base_pitch = float(pipe.find("Pitch_Tempered_RankBasePitch64ftHarmonicNum").text)
            pipes[pipe_id] = (rank_id, midi_note, rank_base_pitch)
    
    if verbose:
        print(f"  Found {len(ranks)} ranks, {len(pipes)} pipes")
    
    # Extract Layers
    for obj_list in root.findall(".//ObjectList[@ObjectType='Pipe_SoundEngine01_Layer']"):
        for layer in obj_list.findall("Pipe_SoundEngine01_Layer"):
            layer_id = int(layer.find("LayerID").text)
            pipe_id = int(layer.find("PipeID").text)
            layers[layer_id] = pipe_id
    
    if verbose:
        print(f"  Found {len(layers)} layers")
    
    # Process ReleaseSamples and update crossfade values
    stats = {
        'total_samples': 0,
        'updated': 0,
        'unchanged': 0,
        'errors': 0
    }
    
    for obj_list in root.findall(".//ObjectList[@ObjectType='Pipe_SoundEngine01_ReleaseSample']"):
        for release_sample in obj_list.findall("Pipe_SoundEngine01_ReleaseSample"):
            stats['total_samples'] += 1
            
            try:
                layer_id = int(release_sample.find("LayerID").text)
                
                # Navigate: LayerID -> PipeID -> (RankID, MIDI, RankBasePitch) -> RankName
                if layer_id not in layers:
                    if verbose:
                        print(f"  Warning: LayerID {layer_id} not found in layers")
                    stats['errors'] += 1
                    continue
                
                pipe_id = layers[layer_id]
                if pipe_id not in pipes:
                    if verbose:
                        print(f"  Warning: PipeID {pipe_id} not found in pipes")
                    stats['errors'] += 1
                    continue
                
                rank_id, midi_note, rank_base_pitch = pipes[pipe_id]
                if rank_id not in ranks:
                    if verbose:
                        print(f"  Warning: RankID {rank_id} not found in ranks")
                    stats['errors'] += 1
                    continue
                
                rank_name = ranks[rank_id]
                
                # Calculate frequency and new crossfade value
                freq_hz = calculate_frequency(midi_note, rank_base_pitch)
                new_crossfade = calculate_crossfade_ms(freq_hz, rank_name, config)
                
                # Update the XML element
                crossfade_elem = release_sample.find("ReleaseCrossfadeLengthMs")
                old_crossfade = int(crossfade_elem.text)
                
                if old_crossfade != new_crossfade:
                    crossfade_elem.text = str(new_crossfade)
                    stats['updated'] += 1
                    if verbose:
                        print(f"  LayerID {layer_id} ({rank_name}, MIDI {midi_note}, {freq_hz:.1f}Hz): {old_crossfade}ms -> {new_crossfade}ms")
                else:
                    stats['unchanged'] += 1
                    
            except Exception as e:
                print(f"  Error processing release sample: {e}")
                stats['errors'] += 1
    
    # Write back to file if not dry run
    if not dry_run:
        # Preserve the original XML declaration and formatting
        # Use short_empty_elements=False to preserve <Tag></Tag> format instead of <Tag />
        tree.write(xml_path, encoding='UTF-8', xml_declaration=True, short_empty_elements=False)
        print(f"✓ File updated successfully")
    else:
        print(f"✓ Dry run complete (no changes written)")
    
    # Print statistics
    print(f"\nStatistics:")
    print(f"  Total release samples: {stats['total_samples']}")
    print(f"  Updated: {stats['updated']}")
    print(f"  Unchanged: {stats['unchanged']}")
    print(f"  Errors: {stats['errors']}")
    
    return stats


def main():
    parser = argparse.ArgumentParser(
        description='Update ReleaseCrossfadeLengthMs in Hauptwerk organ XML files based on fundamental frequency.',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='''
Example usage:
  %(prog)s OpusThree.Organ_Hauptwerk_xml
  %(prog)s --dry-run OpusThree.Organ_Hauptwerk_xml
  %(prog)s --verbose MyOrgan/OrganDefinitions/MyOrgan.Organ_Hauptwerk_xml
  %(prog)s --min-flue 5 --max-flue 40 OpusThree.Organ_Hauptwerk_xml

Configuration:
  Default FLUE: 3ms (high freq) to 35ms (low freq)
  Default REED: 10ms (high freq) to 40ms (low freq)
  Reference frequencies: 8 Hz to 16384 Hz
        '''
    )
    
    parser.add_argument('xml_file', help='Path to .Organ_Hauptwerk_xml file')
    parser.add_argument('--dry-run', action='store_true', help='Preview changes without modifying the file')
    parser.add_argument('-v', '--verbose', action='store_true', help='Print detailed information')
    
    # Configuration overrides
    parser.add_argument('--min-flue', type=int, help='Minimum crossfade for FLUE ranks (ms)')
    parser.add_argument('--max-flue', type=int, help='Maximum crossfade for FLUE ranks (ms)')
    parser.add_argument('--min-reed', type=int, help='Minimum crossfade for REED ranks (ms)')
    parser.add_argument('--max-reed', type=int, help='Maximum crossfade for REED ranks (ms)')
    
    args = parser.parse_args()
    
    # Create config with any overrides
    config = Config()
    if args.min_flue is not None:
        config.MIN_CROSSFADE_MS_FLUE = args.min_flue
    if args.max_flue is not None:
        config.MAX_CROSSFADE_MS_FLUE = args.max_flue
    if args.min_reed is not None:
        config.MIN_CROSSFADE_MS_REED = args.min_reed
    if args.max_reed is not None:
        config.MAX_CROSSFADE_MS_REED = args.max_reed
    
    print(f"\nConfiguration:")
    print(f"  FLUE ranks: {config.MIN_CROSSFADE_MS_FLUE}ms to {config.MAX_CROSSFADE_MS_FLUE}ms")
    print(f"  REED ranks: {config.MIN_CROSSFADE_MS_REED}ms to {config.MAX_CROSSFADE_MS_REED}ms")
    print(f"  Frequency range: {config.MIN_FREQ_HZ_REFERENCE}Hz to {config.MAX_FREQ_HZ_REFERENCE}Hz")
    print()
    
    try:
        process_organ_xml(args.xml_file, config, dry_run=args.dry_run, verbose=args.verbose)
    except FileNotFoundError:
        print(f"Error: File not found: {args.xml_file}", file=sys.stderr)
        sys.exit(1)
    except ET.ParseError as e:
        print(f"Error: Invalid XML: {e}", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == '__main__':
    main()
