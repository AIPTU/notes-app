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
)


class NotesApp:
    def __init__(self):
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
        print_header("APLIKASI CATATAN")
        print("\n1.  Buat Catatan")
        print("2.  Lihat Semua Catatan")
        print("3.  Lihat Detail Catatan")
        print("4.  Edit Catatan")
        print("5.  Hapus Catatan")
        print("6.  Cari Catatan")
        print("7.  Filter berdasarkan Tag")
        print("8.  Filter berdasarkan Prioritas")
        print("9.  Kelola Tag")
        print("10. Impor Catatan")
        print("11. Ekspor Catatan")
        print("12. Statistik")
        print("13. Pengaturan")
        print("14. Bantuan")
        print("0.  Keluar")
        print()

    def create_note_interactive(self):
        print_section("Buat Catatan Baru")

        title = get_user_input("Judul catatan")
        if not title:
            print("Judul tidak boleh kosong. Operasi dibatalkan.")
            return

        content = get_multiline_input("Konten catatan")
        tags_input = get_user_input("Tag (pisahkan dengan koma)", allow_empty=True)
        tags = parse_tags_input(tags_input)
        priority = get_user_input(
            "Prioritas (low/medium/high/none)",
            default=self.config.get("default_priority"),
        )

        if priority not in ["low", "medium", "high", "none"]:
            priority = "none"

        try:
            note = self.note_manager.create_note(title, content, tags, priority)
            print(f"\n✓ Catatan berhasil dibuat! (ID: {note.id[:8]}...)")
        except ValueError as e:
            print(f"\n✗ Gagal membuat catatan: {e}")

    def view_all_notes(self):
        print_section("Semua Catatan")
        notes = self.note_manager.get_all_notes(
            sort_by=self.config.get("sort_order", "modified_desc")
        )

        if not notes:
            print("Belum ada catatan. Buat catatan pertama Anda!")
            return

        display_note_list(notes, show_content_preview=True)
        print(f"\nTotal catatan: {len(notes)}")

    def view_note_detail(self):
        print_section("Detail Catatan")
        notes = self.note_manager.get_all_notes()

        if not notes:
            print("Tidak ada catatan.")
            return

        display_note_list(notes)
        note_id = get_user_input(
            "\nMasukkan ID catatan (8 karakter pertama)", allow_empty=True
        )

        if not note_id:
            return

        matching_notes = [n for n in notes if n.id.startswith(note_id)]

        if not matching_notes:
            print("Catatan tidak ditemukan.")
            return

        if len(matching_notes) > 1:
            print("Beberapa catatan cocok. Harap lebih spesifik.")
            display_note_list(matching_notes)
            return

        display_note_detail(matching_notes[0])

    def edit_note(self):
        print_section("Edit Catatan")
        notes = self.note_manager.get_all_notes()

        if not notes:
            print("Tidak ada catatan.")
            return

        display_note_list(notes)
        note_id = get_user_input("\nMasukkan ID catatan untuk diedit", allow_empty=True)

        if not note_id:
            return

        matching_notes = [n for n in notes if n.id.startswith(note_id)]

        if not matching_notes:
            print("Catatan tidak ditemukan.")
            return

        if len(matching_notes) > 1:
            print("Beberapa catatan cocok. Harap lebih spesifik.")
            return

        note = matching_notes[0]
        display_note_detail(note)

        print("\nKosongkan field untuk mempertahankan nilai saat ini.")

        new_title = get_user_input("Judul baru", allow_empty=True)
        new_content = (
            get_multiline_input("Konten baru")
            if get_user_confirmation("Edit konten?", default=False)
            else None
        )
        new_tags_input = get_user_input(
            "Tag baru (pisahkan dengan koma)", allow_empty=True
        )
        new_tags = parse_tags_input(new_tags_input) if new_tags_input else None
        new_priority = get_user_input(
            "Prioritas baru (low/medium/high/none)", allow_empty=True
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

        print(
            "\n✓ Catatan berhasil diperbarui!"
            if success
            else "\n✗ Gagal memperbarui catatan."
        )

    def delete_note(self):
        print_section("Hapus Catatan")
        notes = self.note_manager.get_all_notes()

        if not notes:
            print("Tidak ada catatan.")
            return

        display_note_list(notes)
        note_id = get_user_input(
            "\nMasukkan ID catatan untuk dihapus", allow_empty=True
        )

        if not note_id:
            return

        matching_notes = [n for n in notes if n.id.startswith(note_id)]

        if not matching_notes:
            print("Catatan tidak ditemukan.")
            return

        if len(matching_notes) > 1:
            print("Beberapa catatan cocok. Harap lebih spesifik.")
            return

        note = matching_notes[0]
        display_note_detail(note)

        if get_user_confirmation("\nYakin ingin menghapus catatan ini?", default=False):
            success = self.note_manager.delete_note(note.id)
            print(
                "\n✓ Catatan berhasil dihapus!"
                if success
                else "\n✗ Gagal menghapus catatan."
            )

    def search_notes(self):
        print_section("Cari Catatan")
        query = get_user_input("Query pencarian", allow_empty=True)

        if not query:
            return

        notes = self.note_manager.get_all_notes()
        results = self.search_engine.search(notes, query)

        print(f"\nDitemukan {len(results)} catatan:")
        display_note_list(results, show_content_preview=True)

    def filter_by_tags(self):
        print_section("Filter berdasarkan Tag")
        all_tags = self.note_manager.get_all_tags()

        if not all_tags:
            print("Tidak ada tag.")
            return

        print("Tag yang tersedia:")
        for i, tag in enumerate(all_tags, 1):
            print(f"  {i}. {tag}")

        tags_input = get_user_input(
            "\nMasukkan tag untuk filter (pisahkan dengan koma)", allow_empty=True
        )

        if not tags_input:
            return

        tags = parse_tags_input(tags_input)
        match_all = get_user_confirmation(
            "Harus semua tag cocok? (Tidak = salah satu tag)", default=False
        )

        notes = self.note_manager.get_all_notes()
        filtered = self.search_engine.filter_by_tags(notes, tags, match_all=match_all)

        print(f"\nDitemukan {len(filtered)} catatan:")
        display_note_list(filtered, show_content_preview=True)

    def filter_by_priority(self):
        print_section("Filter berdasarkan Prioritas")
        priority = get_user_input("Prioritas (low/medium/high/none)", allow_empty=True)

        if not priority or priority not in ["low", "medium", "high", "none"]:
            return

        notes = self.note_manager.get_notes_by_priority(priority)
        print(f"\nDitemukan {len(notes)} catatan dengan prioritas '{priority}':")
        display_note_list(notes, show_content_preview=True)

    def manage_tags(self):
        print_section("Kelola Tag")
        print("1. Lihat semua tag")
        print("2. Tambah tag ke catatan")
        print("3. Hapus tag dari catatan")
        print("4. Lihat catatan berdasarkan tag")

        choice = get_user_input("\nPilihan", allow_empty=True)

        if choice == "1":
            tags = self.note_manager.get_all_tags()
            print(f"\nSemua tag ({len(tags)}):")
            for tag in tags:
                count = len(self.note_manager.get_notes_by_tag(tag))
                print(f"  • {tag} ({count} catatan)")

        elif choice in ["2", "3"]:
            notes = self.note_manager.get_all_notes()
            display_note_list(notes)

            note_id = get_user_input("\nMasukkan ID catatan", allow_empty=True)
            if not note_id:
                return

            matching_notes = [n for n in notes if n.id.startswith(note_id)]
            if not matching_notes:
                print("Catatan tidak ditemukan.")
                return

            note = matching_notes[0]
            print(
                f"\nTag saat ini: {', '.join(note.tags) if note.tags else 'Tidak ada'}"
            )

            tags_input = get_user_input("Tag (pisahkan dengan koma)", allow_empty=True)
            if not tags_input:
                return

            tags = parse_tags_input(tags_input)

            if choice == "2":
                self.note_manager.add_tags_to_note(note.id, tags)
                print("\n✓ Tag berhasil ditambahkan!")
            else:
                self.note_manager.remove_tags_from_note(note.id, tags)
                print("\n✓ Tag berhasil dihapus!")

        elif choice == "4":
            self.filter_by_tags()

    def import_notes(self):
        print_section("Impor Catatan")
        file_path = get_user_input("Path file impor", allow_empty=True)

        if not file_path:
            return

        merge = get_user_confirmation(
            "Gabung dengan catatan yang ada? (Tidak = ganti semua)", default=True
        )
        imported, _ = self.import_export.import_notes(file_path, merge=merge)

        if imported > 0:
            self.note_manager.load_notes()
            print(f"\n✓ Berhasil mengimpor {imported} catatan")
        else:
            print("\n✗ Impor gagal atau tidak ada catatan yang diimpor")

    def export_notes(self):
        print_section("Ekspor Catatan")
        print("1. Ekspor semua catatan")
        print("2. Ekspor berdasarkan tag")
        print("3. Ekspor berdasarkan prioritas")

        choice = get_user_input("\nPilihan", allow_empty=True)
        file_path = get_user_input("Path file ekspor", default="notes_export.json")
        format_type = get_user_input("Format (json/txt)", default="json")

        if format_type not in ["json", "txt"]:
            format_type = "json"

        notes = self.note_manager.get_all_notes()
        count = 0

        if choice == "1":
            success = self.import_export.export_notes(notes, file_path, format_type)
            count = len(notes) if success else 0

        elif choice == "2":
            tag = get_user_input("Tag untuk diekspor", allow_empty=True)
            if tag:
                count = self.import_export.export_by_tag(
                    notes, tag, file_path, format_type
                )

        elif choice == "3":
            priority = get_user_input(
                "Prioritas untuk diekspor (low/medium/high/none)", allow_empty=True
            )
            if priority:
                count = self.import_export.export_by_priority(
                    notes, priority, file_path, format_type
                )

        if count > 0:
            print(f"\n✓ Berhasil mengekspor {count} catatan ke {file_path}")
        else:
            print("\n✗ Ekspor gagal atau tidak ada catatan yang diekspor")

    def show_statistics(self):
        print_section("Statistik")
        stats = self.note_manager.get_statistics()
        storage_stats = self.storage.get_storage_stats()

        print(f"\nTotal Catatan: {stats['total_notes']}")
        print(f"Total Tag: {stats['total_tags']}")
        print(f"Total Kata: {stats['total_words']}")
        print(f"Rata-rata Kata per Catatan: {stats['avg_words_per_note']}")

        print("\nRincian Prioritas:")
        for priority, count in stats["priority_breakdown"].items():
            print(f"  {priority.capitalize()}: {count}")

        print(f"\nUkuran Penyimpanan: {format_file_size(storage_stats['file_size'])}")
        print(
            f"Backup: {storage_stats['backup_count']} "
            f"({format_file_size(storage_stats['total_backup_size'])})"
        )

    def show_settings(self):
        print_section("Pengaturan")
        print(self.config.display())

        if get_user_confirmation("\nUbah pengaturan?", default=False):
            key = get_user_input("Nama pengaturan", allow_empty=True)
            if key and key in self.config.settings:
                value = get_user_input(f"Nilai baru untuk '{key}'", allow_empty=True)
                if value:
                    if value.lower() in ["true", "false"]:
                        value = value.lower() == "true"
                    elif value.isdigit():
                        value = int(value)

                    self.config.set(key, value)
                    print("\n✓ Pengaturan berhasil diperbarui!")

    def show_help(self):
        print_header("BANTUAN")
        print("\nOperasi Dasar:")
        print("  • Buat catatan dengan judul, konten, tag, dan prioritas")
        print("  • Edit catatan yang ada untuk memperbarui field apa pun")
        print("  • Hapus catatan yang tidak diperlukan")
        print("  • Lihat semua catatan atau detail catatan tertentu")

        print("\nCari & Filter:")
        print("  • Pencarian teks lengkap di judul, konten, dan tag")
        print("  • Filter berdasarkan tag tertentu (salah satu atau semua)")
        print("  • Filter berdasarkan tingkat prioritas")

        print("\nTag:")
        print(
            "  • Tag tidak sensitif huruf besar/kecil dan otomatis dihapus duplikatnya"
        )
        print("  • Tambah atau hapus tag dari catatan yang ada")
        print("  • Lihat semua tag dan jumlah penggunaannya")

        print("\nImpor/Ekspor:")
        print("  • Ekspor catatan ke JSON atau teks biasa")
        print("  • Impor catatan dari file JSON")
        print("  • Ekspor subset yang difilter (berdasarkan tag atau prioritas)")

        print("\nTips:")
        print("  • Backup otomatis dibuat sebelum operasi simpan")
        print("  • Gunakan ID catatan pendek (8 karakter pertama) untuk perintah")
        print("  • Tekan Enter 2x untuk menyelesaikan input multiline")
        print("  • Pengaturan disimpan di data/config.json")

        input("\nTekan Enter untuk melanjutkan...")

    def run(self):
        while self.running:
            try:
                self.display_menu()
                choice = get_user_input("Pilih opsi", allow_empty=True)

                if choice == "0":
                    if get_user_confirmation("Keluar dari aplikasi?", default=True):
                        self.running = False
                        print("\nSampai jumpa!")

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
                    print("Opsi tidak valid. Silakan coba lagi.")

                if choice and choice != "0":
                    input("\nTekan Enter untuk melanjutkan...")

            except KeyboardInterrupt:
                print("\n\nTerganggu. Keluar...")
                self.running = False
            except IOError as e:
                print(f"\n✗ Terjadi kesalahan: {e}")
                input("\nTekan Enter untuk melanjutkan...")


def main():
    try:
        app = NotesApp()
        app.run()
    except IOError as e:
        print(f"Kesalahan fatal: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
