#!/usr/bin/env python3
"""
BackupForge - A command-line database backup utility
"""
import sys
from cli.parser import create_parser

def main():
    """Main entry point for the BackupForge CLI utility"""
    parser = create_parser()
    args = parser.parse_args()
    
    # Execute the appropriate command based on subcommand
    if hasattr(args, 'func'):
        args.func(args)
    else:
        parser.print_help()

if __name__ == '__main__':
    main()