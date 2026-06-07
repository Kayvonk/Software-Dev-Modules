# Structs

## What You'll Learn
- How to define and use structs to group related data
- The dot (`.`) and arrow (`->`) operators for field access
- Passing structs by value vs. by pointer
- Arrays of structs and heap-allocated structs
- How structs with self-referential pointers enable linked lists and trees
- Struct padding and memory layout

## Explanation

A struct (short for structure) is C's mechanism for grouping related variables of different types under a single name. Without structs, you might represent a student with three separate variables: `student_name`, `student_age`, `student_gpa`. As soon as you have two students, that becomes six variables. With ten students, it's thirty variables, and the relationships between them are entirely invisible to the type system. A struct bundles those fields together into a single logical unit — now you have one `Student` variable, and everything about that student lives inside it.

When you have a struct variable (not a pointer), you access its fields with the dot operator: `student.name`, `student.age`. When you have a *pointer* to a struct, you use the arrow operator: `ptr->name` is exactly equivalent to `(*ptr).name` — it dereferences the pointer and accesses the field in one step. The arrow operator exists purely for readability and is the universal convention when working through pointers.

Structs in C store their fields in order in memory, but the compiler may insert invisible "padding" bytes between fields to satisfy alignment requirements. This means `sizeof(struct)` can be larger than the sum of its field sizes. The rule of thumb: order your struct fields from largest to smallest type to minimize padding. And remember — when you pass a struct to a function by value, the *entire* struct is copied onto the stack. For large structs, this is expensive. Prefer passing a `const struct *` pointer when the function only needs to read the data.

## Key Concepts

```c
/* Struct definition */
typedef struct {
    char   name[50];
    int    age;
    double gpa;
} Student;

/* Create and initialize */
Student s = {"Alice", 20, 3.9};       /* aggregate initializer  */
Student s2;                            /* uninitialized fields!  */
s2.age = 21;                           /* assign fields manually */
```

```c
/* Dot operator (struct variable) vs arrow operator (struct pointer) */
Student  s   = {"Bob", 22, 3.2};
Student *ptr = &s;

printf("%s\n", s.name);     /* dot: direct field access    */
printf("%s\n", ptr->name);  /* arrow: dereference + access */
printf("%s\n", (*ptr).name);/* equivalent to arrow — ugly  */
```

```c
/* Passing structs: by value (copy) vs by pointer (no copy) */
void print_val(Student s)         { printf("%s\n", s.name); }  /* copies whole struct */
void print_ptr(const Student *s)  { printf("%s\n", s->name); } /* no copy, read-only  */

Student alice = {"Alice", 20, 3.9};
print_val(alice);   /* struct is copied — safe but expensive for large structs */
print_ptr(&alice);  /* pointer passed — fast, and 'const' prevents modification */
```

```c
/* Self-referential struct — basis for linked lists */
typedef struct Node {
    int          value;
    struct Node *next;   /* pointer to another Node */
} Node;

Node *head = NULL;
/* Build: 10 -> 20 -> NULL */
Node *b = malloc(sizeof(Node)); b->value = 20; b->next = NULL;
Node *a = malloc(sizeof(Node)); a->value = 10; a->next = b;
head = a;
```

## Common Mistakes

**Mistake 1: Using dot instead of arrow (or vice versa)**
Using `.` on a pointer or `->` on a non-pointer is a compile error — the compiler will catch it. But it's a common mental slip, especially when a variable name doesn't make its pointer-ness obvious.

```c
Student  s   = {"Alice", 20, 3.9};
Student *ptr = &s;

s.age = 21;       /* correct: s is a struct variable */
ptr->age = 21;    /* correct: ptr is a pointer */

ptr.age = 21;     /* COMPILE ERROR: ptr is a pointer, use -> */
s->age = 21;      /* COMPILE ERROR: s is not a pointer, use . */
```

**Mistake 2: Forgetting that string fields in structs need `strncpy`, not `=`**
You cannot assign a string to a char array field with `=` after initialization.

```c
Student s;
s.name = "Alice";   /* COMPILE ERROR: can't assign to array */

/* Correct: use strncpy */
strncpy(s.name, "Alice", sizeof(s.name) - 1);
s.name[sizeof(s.name) - 1] = '\0';
```

**Mistake 3: Leaking heap-allocated structs in linked lists**
When freeing a linked list, you must save the next pointer *before* freeing the current node, or you lose the chain.

```c
/* WRONG: reading head->next after freeing head */
while (head != NULL) {
    free(head);
    head = head->next;   /* use-after-free! head->next is invalid */
}

/* CORRECT: save next first */
while (head != NULL) {
    Node *next = head->next;   /* save before free */
    free(head);
    head = next;
}
```

## Try It

1. Define a `Rectangle` struct with `width` and `height` (both `double`). Write `area(Rectangle r)` and `perimeter(Rectangle r)` functions. Also write `is_square(const Rectangle *r)` that returns 1 if width equals height.

2. Create an array of 5 `Student` structs. Write a function that sorts them by GPA in descending order (hint: use a simple bubble sort — swap entire structs).

3. Build a linked list of integers from 1 to 5. Write a function `int list_sum(const Node *head)` that returns the sum of all values. Then write `Node *list_reverse(Node *head)` that reverses the list in place.

## Summary

Structs group related data of different types into a single, named unit. Field access uses `.` for struct variables and `->` for struct pointers. Passing structs by pointer (`const struct *`) is more efficient than by value for any struct larger than a few fields. Self-referential structs — containing a pointer to the same type — are the foundation of linked lists, binary trees, and all other pointer-based data structures. Always use `strncpy` for string fields, always free heap-allocated struct members before freeing the struct itself, and always save `->next` before freeing a linked list node.
