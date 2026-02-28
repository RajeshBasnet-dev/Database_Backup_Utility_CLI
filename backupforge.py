#!/usr/bin/env python3
"""
BackupForge - A command-line database backup utility
"""
import sys
from cli.parser import create_parser
try:
    from importlib.metadata import version as get_version
except ImportError:
    # For Python < 3.8
    from importlib_metadata import version as get_version

def print_banner():
    """Print the BackupForge banner with version and tagline"""
    try:
        version = get_version('backupforge-cli')
    except Exception:
        version = "1.0.0"  # Default version
    
    banner = f"""
╔═══════════════════════════════════════╗
║                                       ║
║        🔨 BackupForge v{version}         ║
║   Professional Database Backup Tool   ║
║                                       ║
╚═══════════════════════════════════════╝

    Forging Reliable Database Backups
"""
    print(banner)

def main():
    """Main entry point for the BackupForge CLI utility"""
    # Print banner before executing commands
    print_banner()
    
    parser = create_parser()
    args = parser.parse_args()
    
    # Execute the appropriate command based on subcommand
    if hasattr(args, 'func'):
        return args.func(args)
    else:
        parser.print_help()
        return 0

if __name__ == '__main__':
    sys.exit(main())
