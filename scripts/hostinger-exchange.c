/* Built statically on the runner: no Python or shared libraries needed on Hostinger. */
#define _GNU_SOURCE
#include <ctype.h>
#include <fcntl.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/stat.h>

static void fail(const char *message)
{
    fprintf(stderr, "%s\n", message);
    exit(EXIT_FAILURE);
}

static int release_name(const char *name)
{
    const char *prefix = ".static-release-";
    if (strncmp(name, prefix, strlen(prefix)) != 0)
        return 0;
    name += strlen(prefix);
    if (!isdigit((unsigned char)*name))
        return 0;
    while (isdigit((unsigned char)*name))
        name++;
    if (*name++ != '-' || !isdigit((unsigned char)*name))
        return 0;
    while (isdigit((unsigned char)*name))
        name++;
    return *name == '\0';
}

static void canonical_directory(const char *path, struct stat *info)
{
    if (lstat(path, info) != 0 || !S_ISDIR(info->st_mode))
        fail("Deployment paths must be real directories, not symlinks");
    char *canonical = realpath(path, NULL);
    if (!canonical || strcmp(canonical, path) != 0)
        fail("Deployment paths must be canonical absolute paths without symlink components");
    free(canonical);
}

int main(int argc, char **argv)
{
    if (argc != 3)
        fail("Usage: hostinger-exchange WEB_ROOT STAGE");
    const char *root = argv[1], *stage = argv[2];
    const char *root_name = strrchr(root, '/');
    const char *stage_name = strrchr(stage, '/');
    if (root[0] != '/' || stage[0] != '/' || !root_name || !stage_name
        || root_name == root
        || strcmp(root_name + 1, "public_html") != 0
        || !release_name(stage_name + 1)
        || root_name - root != stage_name - stage
        || strncmp(root, stage, (size_t)(root_name - root)) != 0)
        fail("Unsafe deployment paths");
    struct stat live, staged;
    canonical_directory(root, &live);
    canonical_directory(stage, &staged);
    if (live.st_dev != staged.st_dev)
        fail("Live and staged directories must share a filesystem");
    const char *required[] = {
        "404.html", ".htaccess", "favicon.ico", "styles.css", "theme.js",
        "deployment-version.json", ".deployment-manifest", ".deployment-exchange"
    };
    for (size_t i = 0; i < sizeof(required) / sizeof(required[0]); i++) {
        char *path = NULL;
        if (asprintf(&path, "%s/%s", stage, required[i]) < 0)
            fail("Could not allocate file path");
        struct stat file;
        if (lstat(path, &file) != 0 || !S_ISREG(file.st_mode)) {
            fprintf(stderr, "Missing or invalid staged file: %s\n", path);
            free(path);
            return EXIT_FAILURE;
        }
        free(path);
    }
    /* No non-atomic fallback: a failed exchange leaves the live site untouched. */
    if (renameat2(AT_FDCWD, root, AT_FDCWD, stage, RENAME_EXCHANGE) != 0) {
        perror("Atomic exchange failed");
        return EXIT_FAILURE;
    }
    printf("Exchange complete. Previous site retained in %s\n", stage);
    return EXIT_SUCCESS;
}
