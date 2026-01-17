"""
Main entry point for the notes application.

Provides a command-line interface for all note operations.
"""

import sys
from config import Config
from storage import Storage
from note_manager import NoteManager
from search_engine import SearchEngine
from import_export import ImportExport
from utils import (
    get_user_input,
    get_user_confirmation,
    get_multiline_input,
    display_note_list,
    display_note_detail,
    parse_tags_input,
    print_header,
    print_section,
    format_file_size,
    clear_screen,
)


class NotesApp:
    """
    Main application class providing CLI interface.
    """

    def __init__(self):
        """Initialize the application with all components."""
        self.config = Config()
        self.storage = Storage(
            auto_backup=self.config.get("auto_backup"),
            backup_count=self.config.get("backup_count"),
        )
        self.note_manager = NoteManager(self.storage)
        self.search_engine = SearchEngine(
            case_sensitive=self.config.get("search_case_sensitive")
        )
        self.import_export = ImportExport(self.storage)
        self.running = True

    def display_menu(self):
        """Display main menu."""
        print_header("NOTES APPLICATION")
        print("\n1.  Create Note")
        print("2.  View All Notes")
        print("3.  View Note Details")
        print("4.  Edit Note")
        print("5.  Delete Note")
        print("6.  Search Notes")
        print("7.  Filter by Tags")
        print("8.  Filter by Priority")
        print("9.  Manage Tags")
        print("10. Import Notes")
        print("11. Export Notes")
        print("12. Statistics")
        print("13. Settings")
        print("14. Help")
        print("0.  Exit")
        print()

    def create_note_interactive(self):
        """Interactive note creation."""
        print_section("Create New Note")

        title = get_user_input("Note title")
        if not title:
            print("Title cannot be empty. Operation cancelled.")
            return

        content = get_multiline_input("Note content")

        tags_input = get_user_input("Tags (comma-separated)", allow_empty=True)
        tags = parse_tags_input(tags_input)

        priority = get_user_input(
            "Priority (low/medium/high/none)",
            default=self.config.get("default_priority"),
        )

        if priority not in ["low", "medium", "high", "none"]:
            priority = "none"

        try:
            note = self.note_manager.create_note(title, content, tags, priority)
            print(f"\n✓ Note created successfully! (ID: {note.id[:8]}...)")
        except Exception as e:
            print(f"\n✗ Error creating note: {e}")

    def view_all_notes(self):
        """Display all notes."""
        print_section("All Notes")

        sort_order = self.config.get("sort_order", "modified_desc")
        notes = self.note_manager.get_all_notes(sort_by=sort_order)

        if not notes:
            print("No notes found. Create your first note!")
            return

        display_note_list(notes, show_content_preview=True)
        print(f"\nTotal notes: {len(notes)}")

    def view_note_detail(self):
        """View detailed information about a specific note."""
        print_section("View Note Details")

        notes = self.note_manager.get_all_notes()
        if not notes:
            print("No notes available.")
            return

        # Show list first
        display_note_list(notes)

        note_id = get_user_input(
            "\nEnter note ID (first 8 characters)", allow_empty=True
        )
        if not note_id:
            return

        # Find note by partial ID match
        matching_notes = [n for n in notes if n.id.startswith(note_id)]

        if not matching_notes:
            print("Note not found.")
            return

        if len(matching_notes) > 1:
            print("Multiple notes match. Please be more specific.")
            display_note_list(matching_notes)
            return

        display_note_detail(matching_notes[0])

    def edit_note(self):
        """Edit an existing note."""
        print_section("Edit Note")

        notes = self.note_manager.get_all_notes()
        if not notes:
            print("No notes available.")
            return

        display_note_list(notes)

        note_id = get_user_input("\nEnter note ID to edit", allow_empty=True)
        if not note_id:
            return

        matching_notes = [n for n in notes if n.id.startswith(note_id)]

        if not matching_notes:
            print("Note not found.")
            return

        if len(matching_notes) > 1:
            print("Multiple notes match. Please be more specific.")
            return

        note = matching_notes[0]
        display_note_detail(note)

        print("\nLeave fields empty to keep current values.")

        new_title = get_user_input("New title", allow_empty=True)

        if get_user_confirmation("Edit content?", default=False):
            new_content = get_multiline_input("New content")
        else:
            new_content = None

        new_tags_input = get_user_input("New tags (comma-separated)", allow_empty=True)
        new_tags = parse_tags_input(new_tags_input) if new_tags_input else None

        new_priority = get_user_input(
            "New priority (low/medium/high/none)", allow_empty=True
        )
        if new_priority and new_priority not in ["low", "medium", "high", "none"]:
            new_priority = None

        success = self.note_manager.update_note(
            note.id,
            title=new_title if new_title else None,
            content=new_content,
            tags=new_tags,
            priority=new_priority if new_priority else None,
        )

        if success:
            print("\n✓ Note updated successfully!")
        else:
            print("\n✗ Failed to update note.")

    def delete_note(self):
        """Delete a note."""
        print_section("Delete Note")

        notes = self.note_manager.get_all_notes()
        if not notes:
            print("No notes available.")
            return

        display_note_list(notes)

        note_id = get_user_input("\nEnter note ID to delete", allow_empty=True)
        if not note_id:
            return

        matching_notes = [n for n in notes if n.id.startswith(note_id)]

        if not matching_notes:
            print("Note not found.")
            return

        if len(matching_notes) > 1:
            print("Multiple notes match. Please be more specific.")
            return

        note = matching_notes[0]
        display_note_detail(note)

        if get_user_confirmation(
            "\nAre you sure you want to delete this note?", default=False
        ):
            success = self.note_manager.delete_note(note.id)
            if success:
                print("\n✓ Note deleted successfully!")
            else:
                print("\n✗ Failed to delete note.")

    def search_notes(self):
        """Search notes by text query."""
        print_section("Search Notes")

        query = get_user_input("Search query", allow_empty=True)
        if not query:
            return

        notes = self.note_manager.get_all_notes()
        results = self.search_engine.search(notes, query)

        print(f"\nFound {len(results)} matching note(s):")
        display_note_list(results, show_content_preview=True)

    def filter_by_tags(self):
        """Filter notes by tags."""
        print_section("Filter by Tags")

        all_tags = self.note_manager.get_all_tags()
        if not all_tags:
            print("No tags available.")
            return

        print("Available tags:")
        for i, tag in enumerate(all_tags, 1):
            print(f"  {i}. {tag}")

        tags_input = get_user_input(
            "\nEnter tags to filter (comma-separated)", allow_empty=True
        )
        if not tags_input:
            return

        tags = parse_tags_input(tags_input)
        match_all = get_user_confirmation(
            "Require all tags? (No = any tag)", default=False
        )

        notes = self.note_manager.get_all_notes()
        filtered = self.search_engine.filter_by_tags(notes, tags, match_all=match_all)

        print(f"\nFound {len(filtered)} matching note(s):")
        display_note_list(filtered, show_content_preview=True)

    def filter_by_priority(self):
        """Filter notes by priority."""
        print_section("Filter by Priority")

        priority = get_user_input("Priority (low/medium/high/none)", allow_empty=True)
        if not priority or priority not in ["low", "medium", "high", "none"]:
            return

        notes = self.note_manager.get_notes_by_priority(priority)

        print(f"\nFound {len(notes)} note(s) with priority '{priority}':")
        display_note_list(notes, show_content_preview=True)

    def manage_tags(self):
        """Manage tags for notes."""
        print_section("Manage Tags")

        print("1. View all tags")
        print("2. Add tags to note")
        print("3. Remove tags from note")
        print("4. View notes by tag")

        choice = get_user_input("\nChoice", allow_empty=True)

        if choice == "1":
            tags = self.note_manager.get_all_tags()
            print(f"\nAll tags ({len(tags)}):")
            for tag in tags:
                count = len(self.note_manager.get_notes_by_tag(tag))
                print(f"  • {tag} ({count} notes)")

        elif choice in ["2", "3"]:
            notes = self.note_manager.get_all_notes()
            display_note_list(notes)

            note_id = get_user_input("\nEnter note ID", allow_empty=True)
            if not note_id:
                return

            matching_notes = [n for n in notes if n.id.startswith(note_id)]
            if not matching_notes:
                print("Note not found.")
                return

            note = matching_notes[0]
            print(f"\nCurrent tags: {', '.join(note.tags) if note.tags else 'None'}")

            tags_input = get_user_input("Tags (comma-separated)", allow_empty=True)
            if not tags_input:
                return

            tags = parse_tags_input(tags_input)

            if choice == "2":
                self.note_manager.add_tags_to_note(note.id, tags)
                print("\n✓ Tags added successfully!")
            else:
                self.note_manager.remove_tags_from_note(note.id, tags)
                print("\n✓ Tags removed successfully!")

        elif choice == "4":
            self.filter_by_tags()

    def import_notes(self):
        """Import notes from file."""
        print_section("Import Notes")

        file_path = get_user_input("Import file path", allow_empty=True)
        if not file_path:
            return

        merge = get_user_confirmation(
            "Merge with existing notes? (No = replace all)", default=True
        )

        imported, skipped = self.import_export.import_notes(file_path, merge=merge)

        if imported > 0:
            self.note_manager.load_notes()  # Reload notes
            print(f"\n✓ Imported {imported} note(s)")
            if skipped > 0:
                print(f"  Skipped {skipped} invalid note(s)")
        else:
            print("\n✗ Import failed or no notes imported")

    def export_notes(self):
        """Export notes to file."""
        print_section("Export Notes")

        print("1. Export all notes")
        print("2. Export by tag")
        print("3. Export by priority")

        choice = get_user_input("\nChoice", allow_empty=True)

        file_path = get_user_input("Export file path", default="notes_export.json")
        format_type = get_user_input("Format (json/txt)", default="json")

        if format_type not in ["json", "txt"]:
            format_type = "json"

        notes = self.note_manager.get_all_notes()
        count = 0

        if choice == "1":
            success = self.import_export.export_notes(notes, file_path, format_type)
            count = len(notes) if success else 0

        elif choice == "2":
            tag = get_user_input("Tag to export", allow_empty=True)
            if tag:
                count = self.import_export.export_by_tag(
                    notes, tag, file_path, format_type
                )

        elif choice == "3":
            priority = get_user_input(
                "Priority to export (low/medium/high/none)", allow_empty=True
            )
            if priority:
                count = self.import_export.export_by_priority(
                    notes, priority, file_path, format_type
                )

        if count > 0:
            print(f"\n✓ Exported {count} note(s) to {file_path}")
        else:
            print("\n✗ Export failed or no notes exported")

    def show_statistics(self):
        """Display application statistics."""
        print_section("Statistics")

        stats = self.note_manager.get_statistics()
        storage_stats = self.storage.get_storage_stats()

        print(f"\nTotal Notes: {stats['total_notes']}")
        print(f"Total Tags: {stats['total_tags']}")
        print(f"Total Words: {stats['total_words']}")
        print(f"Average Words per Note: {stats['avg_words_per_note']}")

        print("\nPriority Breakdown:")
        for priority, count in stats["priority_breakdown"].items():
            print(f"  {priority.capitalize()}: {count}")

        print(f"\nStorage Size: {format_file_size(storage_stats['file_size'])}")
        print(
            f"Backups: {storage_stats['backup_count']} ({format_file_size(storage_stats['total_backup_size'])})"
        )

    def show_settings(self):
        """Display and modify settings."""
        print_section("Settings")

        print(self.config.display())

        if get_user_confirmation("\nModify settings?", default=False):
            key = get_user_input("Setting name", allow_empty=True)
            if key and key in self.config.settings:
                value = get_user_input(f"New value for '{key}'", allow_empty=True)
                if value:
                    # Try to parse as appropriate type
                    if value.lower() in ["true", "false"]:
                        value = value.lower() == "true"
                    elif value.isdigit():
                        value = int(value)

                    self.config.set(key, value)
                    print("\n✓ Setting updated!")

    def show_help(self):
        """Display help information."""
        print_header("HELP")

        print("\nBasic Operations:")
        print("  • Create notes with title, content, tags, and priority")
        print("  • Edit existing notes to update any field")
        print("  • Delete notes you no longer need")
        print("  • View all notes or specific note details")

        print("\nSearch & Filter:")
        print("  • Full-text search across titles, content, and tags")
        print("  • Filter by specific tags (any or all)")
        print("  • Filter by priority level")

        print("\nTags:")
        print("  • Tags are case-insensitive and automatically deduplicated")
        print("  • Add or remove tags from existing notes")
        print("  • View all tags and their usage counts")

        print("\nImport/Export:")
        print("  • Export notes to JSON or plain text")
        print("  • Import notes from JSON files")
        print("  • Export filtered subsets (by tag or priority)")

        print("\nTips:")
        print("  • Automatic backups are created before save operations")
        print("  • Use short note IDs (first 8 characters) for commands")
        print("  • Press Enter twice to finish multiline input")
        print("  • Settings are persisted in data/config.json")

        input("\nPress Enter to continue...")

    def run(self):
        """Main application loop."""
        while self.running:
            try:
                self.display_menu()
                choice = get_user_input("Select option", allow_empty=True)

                if choice == "0":
                    if get_user_confirmation("Exit application?", default=True):
                        self.running = False
                        print("\nGoodbye!")

                elif choice == "1":
                    self.create_note_interactive()
                elif choice == "2":
                    self.view_all_notes()
                elif choice == "3":
                    self.view_note_detail()
                elif choice == "4":
                    self.edit_note()
                elif choice == "5":
                    self.delete_note()
                elif choice == "6":
                    self.search_notes()
                elif choice == "7":
                    self.filter_by_tags()
                elif choice == "8":
                    self.filter_by_priority()
                elif choice == "9":
                    self.manage_tags()
                elif choice == "10":
                    self.import_notes()
                elif choice == "11":
                    self.export_notes()
                elif choice == "12":
                    self.show_statistics()
                elif choice == "13":
                    self.show_settings()
                elif choice == "14":
                    self.show_help()
                else:
                    print("Invalid option. Please try again.")

                if choice and choice != "0":
                    input("\nPress Enter to continue...")

            except KeyboardInterrupt:
                print("\n\nInterrupted. Exiting...")
                self.running = False
            except Exception as e:
                print(f"\n✗ An error occurred: {e}")
                input("\nPress Enter to continue...")


def main():
    """Application entry point."""
    try:
        app = NotesApp()
        app.run()
    except Exception as e:
        print(f"Fatal error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
