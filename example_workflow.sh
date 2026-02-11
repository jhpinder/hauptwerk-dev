#!/bin/bash
#
# example_workflow.sh - Example workflow for updating organ crossfades
#
# This demonstrates how you might integrate the crossfade updater into
# your organ development workflow.
#

set -e

# Configuration
ORGAN_FILE="OpusThree.Organ_Hauptwerk_xml"
BACKUP_DIR="backups"
TIMESTAMP=$(date +"%Y%m%d_%H%M%S")

# Colors
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
NC='\033[0m'

echo -e "${BLUE}═══════════════════════════════════════════════════════════${NC}"
echo -e "${BLUE}  Hauptwerk Organ Update Workflow Example${NC}"
echo -e "${BLUE}═══════════════════════════════════════════════════════════${NC}"
echo ""

# Step 1: Create backup
echo -e "${YELLOW}Step 1: Creating backup...${NC}"
mkdir -p "$BACKUP_DIR"
cp "$ORGAN_FILE" "$BACKUP_DIR/${ORGAN_FILE}.${TIMESTAMP}.backup"
echo -e "${GREEN}✓ Backup created: $BACKUP_DIR/${ORGAN_FILE}.${TIMESTAMP}.backup${NC}"
echo ""

# Step 2: Dry run to preview changes
echo -e "${YELLOW}Step 2: Previewing changes (dry run)...${NC}"
./update_crossfades.sh --dry-run "$ORGAN_FILE"
echo ""

# Step 3: Ask for confirmation
echo -e "${YELLOW}Step 3: Review changes above${NC}"
read -p "Do you want to proceed with the update? (y/n) " -n 1 -r
echo ""
if [[ ! $REPLY =~ ^[Yy]$ ]]; then
    echo "Update cancelled."
    exit 0
fi
echo ""

# Step 4: Apply changes
echo -e "${YELLOW}Step 4: Applying changes...${NC}"
./update_crossfades.sh "$ORGAN_FILE"
echo ""

# Step 5: Summary
echo -e "${GREEN}═══════════════════════════════════════════════════════════${NC}"
echo -e "${GREEN}  Workflow Complete${NC}"
echo -e "${GREEN}═══════════════════════════════════════════════════════════${NC}"
echo ""
echo "Next steps:"
echo "  1. Test the organ in Hauptwerk"
echo "  2. If satisfied, you can delete the backup"
echo "  3. If not, restore from: $BACKUP_DIR/${ORGAN_FILE}.${TIMESTAMP}.backup"
echo ""
