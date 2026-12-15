/* Native Zenity GTK4 test probe; loaded only into the isolated test subprocess.
 * Uses exported GTK/GLib functions so tests need no GTK development headers.
 * Records rendered cells and text, then clicks OK/Back and finally Cancel.
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>

extern unsigned int g_timeout_add(unsigned int, int (*)(void *), void *);
extern void *gtk_window_get_toplevels(void);
extern unsigned int g_list_model_get_n_items(void *);
extern void *g_list_model_get_item(void *, unsigned int);
extern void *gtk_widget_get_first_child(void *);
extern void *gtk_widget_get_next_sibling(void *);
extern const char *g_type_name_from_instance(void *);
extern unsigned long gtk_label_get_type(void);
extern unsigned long gtk_button_get_type(void);
extern unsigned long gtk_column_view_get_type(void);
extern unsigned long gtk_text_view_get_type(void);
extern int g_type_check_instance_is_a(void *, unsigned long);
extern const char *gtk_label_get_text(void *);
extern const char *gtk_button_get_label(void *);
extern void *gtk_column_view_get_columns(void *);
extern const char *gtk_column_view_column_get_title(void *);
extern void *gtk_column_view_get_model(void *);
extern int gtk_selection_model_select_item(void *, unsigned int, int);
extern void *gtk_text_view_get_buffer(void *);
extern void g_object_get(void *, const char *, ...);
extern void g_signal_emit_by_name(void *, const char *, ...);
extern void *g_object_ref(void *);
extern void g_object_unref(void *);
extern void g_free(void *);

static void *accept_button, *cancel_button;
static unsigned row_number;
static int is_list;

static void *column_view_in(void *widget) {
    if (g_type_check_instance_is_a(widget, gtk_column_view_get_type())) return widget;
    for (void *child = gtk_widget_get_first_child(widget); child;
         child = gtk_widget_get_next_sibling(child)) {
        void *view = column_view_in(child);
        if (view) return view;
    }
    return NULL;
}

static void field(FILE *out, const char *value) {
    fprintf(out, "%s%c", value ? value : "", 0);
}

static void number(FILE *out, unsigned value) {
    fprintf(out, "%u%c", value, 0);
}

static const char *label_in(void *widget) {
    if (g_type_check_instance_is_a(widget, gtk_label_get_type()))
        return gtk_label_get_text(widget);
    for (void *child = gtk_widget_get_first_child(widget); child;
         child = gtk_widget_get_next_sibling(child)) {
        const char *label = label_in(child);
        if (label) return label;
    }
    return NULL;
}

static void walk(void *widget, FILE *out) {
    const char *type = g_type_name_from_instance(widget);
    if (g_type_check_instance_is_a(widget, gtk_column_view_get_type())) {
        is_list = 1;
        void *columns = gtk_column_view_get_columns(widget);
        for (unsigned i = 0; i < g_list_model_get_n_items(columns); i++) {
            void *column = g_list_model_get_item(columns, i);
            field(out, "COLUMN"); number(out, i);
            field(out, gtk_column_view_column_get_title(column));
            g_object_unref(column);
        }
        void *model = gtk_column_view_get_model(widget);
        field(out, "MODEL"); field(out, g_type_name_from_instance(model));
        field(out, "ROWS"); number(out, g_list_model_get_n_items(model));
        gtk_selection_model_select_item(model, 0, 1);
    }
    if (strcmp(type, "GtkColumnViewRowWidget") == 0) {
        unsigned column = 0;
        for (void *cell = gtk_widget_get_first_child(widget); cell;
             cell = gtk_widget_get_next_sibling(cell)) {
            if (strcmp(g_type_name_from_instance(cell), "GtkColumnViewCellWidget") != 0)
                continue;
            field(out, "CELL"); number(out, row_number); number(out, column++);
            field(out, label_in(cell));
        }
        if (column) row_number++;
    }
    if (g_type_check_instance_is_a(widget, gtk_text_view_get_type())) {
        char *text = NULL;
        g_object_get(gtk_text_view_get_buffer(widget), "text", &text, NULL);
        field(out, "TEXT"); field(out, text);
        g_free(text);
    }
    if (g_type_check_instance_is_a(widget, gtk_button_get_type())) {
        const char *label = gtk_button_get_label(widget);
        if (label && (!strcmp(label, "OK") || !strcmp(label, "_OK") ||
                      !strcmp(label, "BACK") || !strcmp(label, "Close") ||
                      !strcmp(label, "_Close")))
            accept_button = g_object_ref(widget);
        if (label && (!strcmp(label, "Cancel") || !strcmp(label, "_Cancel")))
            cancel_button = g_object_ref(widget);
    }
    for (void *child = gtk_widget_get_first_child(widget); child;
         child = gtk_widget_get_next_sibling(child))
        walk(child, out);
}

static int inspect_dialog(void *ignored) {
    (void)ignored;
    void *windows = gtk_window_get_toplevels();
    if (!g_list_model_get_n_items(windows)) return 1;
    char path[4096];
    const char *directory = getenv("RTD_GTK_PROBE_DIR");
    void *window = g_list_model_get_item(windows, 0);
    void *view = column_view_in(window);
    const char *expected = getenv("RTD_GTK_PROBE_EXPECTED_ROWS");
    if (view && expected) {
        unsigned rows = g_list_model_get_n_items(gtk_column_view_get_model(view));
        snprintf(path, sizeof(path), "%s/loading-counts", directory);
        FILE *progress = fopen(path, "a");
        if (progress) { fprintf(progress, "%u\n", rows); fclose(progress); }
        if (rows < strtoul(expected, NULL, 10)) { g_object_unref(window); return 1; }
    }
    snprintf(path, sizeof(path), "%s/window-%ld.bin", directory, (long)getpid());
    FILE *out = fopen(path, "wb");
    if (!out) return 0;
    walk(window, out);
    fclose(out);
    unsigned picker = 0;
    if (is_list) {
        snprintf(path, sizeof(path), "%s/picker-count", directory);
        FILE *count = fopen(path, "r");
        if (count) { (void)fscanf(count, "%u", &picker); fclose(count); }
        count = fopen(path, "w");
        if (count) { fprintf(count, "%u\n", ++picker); fclose(count); }
    }
    void *button = is_list && picker > 1 ? cancel_button : accept_button;
    if (button) g_signal_emit_by_name(button, "clicked");
    if (accept_button) g_object_unref(accept_button);
    if (cancel_button) g_object_unref(cancel_button);
    g_object_unref(window);
    return 0;
}

__attribute__((constructor)) static void install_probe(void) {
    if (!getenv("RTD_GTK_PROBE_DIR")) return;
    /* Do not inject into anything the tested Zenity process might launch. */
    unsetenv("LD_PRELOAD");
    g_timeout_add(500, inspect_dialog, NULL);
}
