/*
 * Lesson 09: Structs
 * Module 07 — C Fundamentals
 *
 * A struct (structure) is a user-defined type that groups related variables
 * of different types under a single name.
 *
 * MENTAL MODEL: A struct is like a form or record with labeled fields.
 * A patient record might have: name (string), age (int), height (double).
 * Instead of three separate variables floating around, a struct bundles
 * them together as one logical unit.
 *
 * Structs are the foundation of object-oriented programming in C —
 * they give you data bundling. (C++ adds methods to get full OOP.)
 */

#include <stdio.h>
#include <stdlib.h>
#include <string.h>

/* =========================================================================
 * STRUCT DEFINITIONS
 * ========================================================================= */

/* Basic struct definition */
struct Point {
    double x;
    double y;
};

/* typedef lets you use 'Vector2D' instead of 'struct Vector2D' */
typedef struct {
    double x;
    double y;
} Vector2D;

/* Struct with various field types */
typedef struct {
    char   name[50];    /* fixed-size string — stored INSIDE the struct */
    int    age;
    double gpa;
    int    id;
} Student;

/* =========================================================================
 * STRUCT WITH A POINTER TO ITSELF — the basis of linked lists, trees, etc.
 * ========================================================================= */
typedef struct Node {
    int         value;
    struct Node *next;   /* MUST use 'struct Node', not just 'Node', here */
                         /* because the typedef isn't complete yet */
} Node;

/* =========================================================================
 * FUNCTION PROTOTYPES
 * ========================================================================= */
void        print_student(const Student *s);       /* pass by pointer: no copy */
Student     create_student(const char *name, int age, double gpa, int id);
double      distance(struct Point a, struct Point b);
Node       *list_prepend(Node *head, int value);
void        list_print(const Node *head);
void        list_free(Node *head);

/* =========================================================================
 * MAIN
 * ========================================================================= */
int main(void)
{
    /* ===================================================================
     * CREATING AND USING STRUCTS
     * =================================================================== */
    printf("=== Basic struct usage ===\n");

    /* Declare and initialize with a struct literal */
    struct Point origin = {0.0, 0.0};
    struct Point p1     = {3.0, 4.0};

    /* Access fields with the dot operator '.' */
    printf("origin: (%.1f, %.1f)\n", origin.x, origin.y);
    printf("p1:     (%.1f, %.1f)\n", p1.x,     p1.y);
    printf("distance from origin to p1: %.2f\n", distance(origin, p1));

    /* Modify fields */
    p1.x = 6.0;
    p1.y = 8.0;
    printf("p1 after modification: (%.1f, %.1f)\n", p1.x, p1.y);

    /* ===================================================================
     * TYPEDEF STRUCTS
     * =================================================================== */
    printf("\n=== typedef struct ===\n");

    Vector2D v = {1.0, 2.0};   /* no 'struct' keyword needed with typedef */
    printf("Vector: (%.1f, %.1f)\n", v.x, v.y);

    /* ===================================================================
     * STRUCTS AS FUNCTION ARGUMENTS — by value vs. by pointer
     *
     * Passing a struct BY VALUE copies the entire struct.
     * For large structs, this is expensive. Prefer pointers.
     * Passing BY POINTER means the function works directly on the original.
     * =================================================================== */
    printf("\n=== Students ===\n");

    Student s1 = create_student("Alice",  20, 3.9, 1001);
    Student s2 = create_student("Bob",    22, 3.2, 1002);
    Student s3 = create_student("Carol",  21, 3.7, 1003);

    print_student(&s1);   /* pass address — no copy of the struct */
    print_student(&s2);
    print_student(&s3);

    /* Direct struct assignment — copies all fields */
    Student s_copy = s1;
    s_copy.age = 25;           /* modifying the copy */
    printf("\nOriginal s1 age: %d\n", s1.age);     /* unchanged */
    printf("Copy's age:      %d\n",   s_copy.age); /* changed */

    /* ===================================================================
     * POINTERS TO STRUCTS AND THE ARROW OPERATOR
     *
     * When you have a pointer to a struct, use '->' to access fields.
     * ptr->field  is shorthand for  (*ptr).field
     * =================================================================== */
    printf("\n=== Pointer to struct (arrow operator) ===\n");

    Student *sp = &s1;

    /* These two lines are identical: */
    printf("Name via dot:   %s\n", (*sp).name);   /* dereference then dot */
    printf("Name via arrow: %s\n", sp->name);     /* arrow: shorter, preferred */

    sp->age = 21;   /* modify field through pointer */
    printf("Updated age: %d\n", s1.age);   /* s1 itself was modified */

    /* Heap-allocated struct */
    Student *heap_student = (Student *)malloc(sizeof(Student));
    if (heap_student == NULL) { return 1; }

    strncpy(heap_student->name, "David", sizeof(heap_student->name) - 1);
    heap_student->name[sizeof(heap_student->name) - 1] = '\0';
    heap_student->age = 23;
    heap_student->gpa = 3.5;
    heap_student->id  = 1004;

    printf("\nHeap student: ");
    print_student(heap_student);

    free(heap_student);
    heap_student = NULL;

    /* ===================================================================
     * ARRAY OF STRUCTS — the most common pattern
     * =================================================================== */
    printf("\n=== Array of structs ===\n");

    Student class_roster[] = {
        {"Eve",   19, 4.0, 1005},
        {"Frank", 20, 3.1, 1006},
        {"Grace", 22, 3.8, 1007},
    };

    int num_students = sizeof(class_roster) / sizeof(class_roster[0]);
    for (int i = 0; i < num_students; i++) {
        print_student(&class_roster[i]);
    }

    /* ===================================================================
     * LINKED LIST — structs pointing to structs
     * =================================================================== */
    printf("\n=== Linked list using structs ===\n");

    Node *head = NULL;
    head = list_prepend(head, 30);
    head = list_prepend(head, 20);
    head = list_prepend(head, 10);
    /* List is now: 10 -> 20 -> 30 -> NULL */

    list_print(head);
    list_free(head);
    head = NULL;

    /* ===================================================================
     * STRUCT PADDING AND MEMORY LAYOUT
     *
     * The compiler adds padding bytes between struct fields to ensure
     * each field is "aligned" to its natural alignment boundary.
     * This can cause a struct's size to be LARGER than you'd expect.
     * =================================================================== */
    printf("\n=== Struct sizes and padding ===\n");

    /* 1 char + 3 bytes padding + 1 int = 8 bytes (not 5) */
    struct Padded {
        char  c;   /* 1 byte, then 3 bytes padding for alignment */
        int   i;   /* 4 bytes, starts at offset 4 */
    };

    /* No padding: fields are ordered large-to-small or same size */
    struct Packed {
        int   i;   /* 4 bytes at offset 0 */
        char  c;   /* 1 byte  at offset 4, then 3 bytes padding at end */
    };

    printf("sizeof(struct Padded): %zu\n", sizeof(struct Padded));
    printf("sizeof(struct Packed): %zu\n", sizeof(struct Packed));
    printf("(both likely 8 — padding for alignment)\n");

    return 0;
}

/* =========================================================================
 * FUNCTION IMPLEMENTATIONS
 * ========================================================================= */

void print_student(const Student *s)
{
    /* 'const Student *' — we promise not to modify *s through this pointer */
    printf("  [%d] %-10s  age: %d  GPA: %.2f\n",
           s->id, s->name, s->age, s->gpa);
}

Student create_student(const char *name, int age, double gpa, int id)
{
    Student s;
    /* Use strncpy for safe string copy; manually ensure null termination */
    strncpy(s.name, name, sizeof(s.name) - 1);
    s.name[sizeof(s.name) - 1] = '\0';
    s.age = age;
    s.gpa = gpa;
    s.id  = id;
    return s;   /* returns a copy — fine for small structs */
}

double distance(struct Point a, struct Point b)
{
    /* Pythagorean theorem: sqrt((x2-x1)^2 + (y2-y1)^2) */
    double dx = b.x - a.x;
    double dy = b.y - a.y;

    /* Manual sqrt via Newton's method to avoid #include <math.h> */
    double val = dx*dx + dy*dy;
    if (val == 0.0) return 0.0;
    double est = val;
    for (int i = 0; i < 50; i++) est = (est + val / est) / 2.0;
    return est;
}

Node *list_prepend(Node *head, int value)
{
    Node *new_node = (Node *)malloc(sizeof(Node));
    if (new_node == NULL) return head;  /* allocation failed — return unchanged list */
    new_node->value = value;
    new_node->next  = head;   /* new node points to old head */
    return new_node;          /* new node IS the new head */
}

void list_print(const Node *head)
{
    printf("List: ");
    for (const Node *n = head; n != NULL; n = n->next) {
        printf("%d -> ", n->value);
    }
    printf("NULL\n");
}

void list_free(Node *head)
{
    /* Must save next BEFORE freeing current node */
    while (head != NULL) {
        Node *next = head->next;   /* save the next pointer */
        free(head);                /* free current node */
        head = next;               /* advance to next */
    }
}

/*
 * Exercise:
 * 1. Add a 'year' field (int, 1-4 for freshman/sophomore/junior/senior) to
 *    Student. Update create_student() and print_student() accordingly.
 *
 * 2. Write a function:
 *    Student *find_student(Student *roster, int count, int id);
 *    that returns a pointer to the student with the given ID, or NULL.
 *
 * 3. Implement list_append(Node **head, int value) that adds a node to
 *    the END of the linked list. You'll need to traverse to find the tail.
 *    Why does this take Node** (pointer to pointer) instead of Node*?
 *
 * 4. Add a 'double balance' field to a new BankAccount struct. Write
 *    deposit(BankAccount *acct, double amount) and
 *    withdraw(BankAccount *acct, double amount) — withdraw should fail
 *    (return 0) if the balance would go negative.
 */
