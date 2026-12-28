// SPDX-License-Identifier: GPL-3.0-only
// Minimal TI-84 Plus direct-USB tool on tilibs (libticables2/libticalcs2, GPL).
// usage: tiusb info | list | backup DIR | get NAME FILE | put FILE [--overwrite NAME]
// put refuses to replace an existing calculator variable unless --overwrite names it.
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <glib.h>
#include <ticonv.h>
#include <tifiles.h>
#include <ticables.h>
#include <ticalcs.h>

static CalcHandle *calc; static CableHandle *cable;

static int fail(const char *what, int err) {
  char *msg = NULL;
  if (ticalcs_error_get(err, &msg) && ticables_error_get(err, &msg)) msg = NULL;
  fprintf(stderr, "ERROR %s: code %d%s%s\n", what, err, msg ? ": " : "", msg ? msg : "");
  if (msg) g_free(msg);
  return 1;
}

static int open_calc(void) {
  CableDeviceInfo *list; int n = 0;
  ticables_get_usb_device_info(&list, &n);
  if (n != 1) { fprintf(stderr, "ERROR expected exactly 1 TI USB device, found %d\n", n); ticables_free_usb_device_info(list); return 1; }
  CalcModel model = ticalcs_device_info_to_model(&list[0]);
  fprintf(stderr, "usb device: family=%d variant=%d -> model %s\n", list[0].family, list[0].variant, ticalcs_model_to_string(model));
  ticables_free_usb_device_info(list);
  if (model != CALC_TI84P_USB) { fprintf(stderr, "ERROR refusing: not a TI-84 Plus (USB)\n"); return 1; }
  cable = ticables_handle_new(CABLE_USB, PORT_1);
  calc = ticalcs_handle_new(model);
  if (!cable || !calc) { fprintf(stderr, "ERROR handle_new\n"); return 1; }
  int err = ticalcs_cable_attach(calc, cable);
  if (err) return fail("cable_attach", err);
  ticables_options_set_timeout(cable, 50);
  // The first exchange after a previous session often times out once; reset the pipe and retry.
  for (int tries = 1; (err = ticalcs_calc_isready(calc)); tries++) {
    if (tries == 3) return fail("isready (calculator busy or not on home screen?)", err);
    fprintf(stderr, "isready attempt %d failed (%d), resetting cable\n", tries, err);
    ticables_cable_reset(cable);
  }
  return 0;
}

static char *utf8name(VarEntry *ve) { return ticonv_varname_to_utf8(CALC_TI84P_USB, ve->name, ve->type); }

// Calls fn for every variable; returns first nonzero.
static int each_var(GNode *vars, int (*fn)(VarEntry *, int, void *), void *ctx) {
  int idx = 0, rc = 0;
  for (guint i = 0; i < g_node_n_children(vars); i++) {
    GNode *folder = g_node_nth_child(vars, i);
    for (guint j = 0; j < g_node_n_children(folder); j++) {
      int r = fn((VarEntry *)g_node_nth_child(folder, j)->data, idx++, ctx);
      if (r && !rc) rc = r;
    }
  }
  return rc;
}

static int print_var(VarEntry *ve, int idx, void *ctx) {
  (void)ctx; char *n = utf8name(ve);
  printf("%d\t%s\t%s\t0x%02x\t%u\t%s\n", idx, n, tifiles_vartype2string(CALC_TI84P_USB, ve->type), ve->type,
         ve->size, tifiles_attribute_to_string((FileAttr)ve->attr));
  ticonv_utf8_free(n); return 0;
}

static int backup_var(VarEntry *ve, int idx, void *ctx) {
  const char *dir = ctx; char path[2048];
  char *fn = ticonv_varname_to_filename(CALC_TI84P_USB, ve->name, ve->type);
  snprintf(path, sizeof path, "%s/%03d_%s.%s", dir, idx, fn, tifiles_vartype2fext(CALC_TI84P_USB, ve->type));
  ticonv_gfe_free(fn);
  int err = ticalcs_calc_recv_var2(calc, MODE_NORMAL, path, ve);
  char *n = utf8name(ve);
  printf("%s\t%s\t%s\n", err ? "FAIL" : "OK", n, path); ticonv_utf8_free(n);
  if (err) fail("recv_var", err);
  return err ? 1 : 0;
}

struct find { const char *name; VarEntry *hit; int count; };
static int find_var(VarEntry *ve, int idx, void *ctx) {
  (void)idx; struct find *f = ctx; char *n = utf8name(ve);
  if (!strcmp(n, f->name)) { f->hit = ve; f->count++; }
  ticonv_utf8_free(n); return 0;
}

int main(int argc, char **argv) {
  if (argc < 2) { fprintf(stderr, "usage: tiusb info|list|backup DIR|get NAME FILE|put FILE [--overwrite NAME]\n"); return 2; }
  ticables_library_init(); ticalcs_library_init();
  int rc = open_calc();
  GNode *vars = NULL, *apps = NULL; int err;
  if (rc) goto out;
  const char *cmd = argv[1];
  if (!strcmp(cmd, "info")) {
    CalcInfos infos; char s[2048] = {0}; uint32_t ram = 0, flash = 0;
    if ((err = ticalcs_calc_get_version(calc, &infos))) { rc = fail("get_version", err); goto out; }
    ticalcs_infos_to_string(&infos, s, sizeof s); printf("%s\n", s);
    if (!ticalcs_calc_get_memfree(calc, &ram, &flash)) printf("free RAM %u, free flash %u\n", ram, flash);
    goto out;
  }
  if ((err = ticalcs_calc_get_dirlist(calc, &vars, &apps))) { rc = fail("get_dirlist", err); goto out; }
  // Measured 2026-12-13: a request sent right after the listing's End of Transmission got no
  // reply in 2/3 tries; with 500-1000 ms pause 6/6 worked. Override with TIUSB_SETTLE_MS.
  const char *d = getenv("TIUSB_SETTLE_MS");
  g_usleep(1000 * (d ? atoi(d) : 500));
  if (!strcmp(cmd, "list")) {
    printf("idx\tname\ttype\ttypeid\tsize\tattr\n"); each_var(vars, print_var, NULL);
    printf("apps:\n"); each_var(apps, print_var, NULL);
  } else if (!strcmp(cmd, "backup") && argc == 3) {
    rc = each_var(vars, backup_var, argv[2]);
  } else if (!strcmp(cmd, "get") && argc == 4) {
    struct find f = {argv[2], NULL, 0}; each_var(vars, find_var, &f);
    if (f.count != 1) { fprintf(stderr, "ERROR %d variables named %s\n", f.count, argv[2]); rc = 4; goto out; }
    if ((err = ticalcs_calc_recv_var2(calc, MODE_NORMAL, argv[3], f.hit))) rc = fail("recv_var", err);
    else printf("OK got %s -> %s\n", argv[2], argv[3]);
  } else if (!strcmp(cmd, "put") && (argc == 3 || (argc == 5 && !strcmp(argv[3], "--overwrite")))) {
    FileContent *c = tifiles_content_create_regular(CALC_TI84P_USB);
    if ((err = tifiles_file_read_regular(argv[2], c)) || c->num_entries != 1) { rc = fail("read file (need 1 var)", err); goto out; }
    char *n = utf8name(c->entries[0]);
    struct find f = {n, NULL, 0}; each_var(vars, find_var, &f);
    if (f.count && !(argc == 5 && !strcmp(argv[4], n))) {
      fprintf(stderr, "ERROR refusing to overwrite existing %s (pass --overwrite %s)\n", n, n); rc = 3;
    } else if ((err = ticalcs_calc_send_var2(calc, MODE_NORMAL, argv[2]))) rc = fail("send_var", err);
    else printf("OK put %s (%s)\n", n, f.count ? "replaced" : "new");
    ticonv_utf8_free(n); tifiles_content_delete_regular(c);
  } else { fprintf(stderr, "bad command\n"); rc = 2; }
out:
  if (vars) ticalcs_dirlist_destroy(&vars);
  if (apps) ticalcs_dirlist_destroy(&apps);
  if (calc) { ticalcs_cable_detach(calc); ticalcs_handle_del(calc); }
  if (cable) ticables_handle_del(cable);
  return rc;
}
