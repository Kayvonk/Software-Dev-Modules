// =============================================================================
// Module 13 - Lesson 08: LINQ (Language Integrated Query)
// Covers query syntax vs method syntax, common operators,
// joining collections, SelectMany, and real-world custom objects
// =============================================================================

using System.Linq;

// =============================================================================
// SECTION 1: The data set — students and grades
// =============================================================================

var students = new List<Student>
{
    new(1, "Alice",   "Computer Science",  new[] { 92, 88, 95, 100, 87 }),
    new(2, "Bob",     "Mathematics",       new[] { 75, 82, 79, 68, 91  }),
    new(3, "Charlie", "Computer Science",  new[] { 60, 55, 70, 65, 72  }),
    new(4, "Diana",   "Physics",           new[] { 98, 97, 96, 99, 100 }),
    new(5, "Eve",     "Mathematics",       new[] { 88, 90, 85, 92, 94  }),
    new(6, "Frank",   "Physics",           new[] { 45, 50, 55, 60, 48  }),
    new(7, "Grace",   "Computer Science",  new[] { 78, 82, 80, 85, 88  }),
};

// =============================================================================
// SECTION 2: Query syntax vs Method syntax
// Both produce identical results — the compiler converts query syntax into
// method calls. Choose based on readability.
// =============================================================================

Console.WriteLine("=== Query Syntax vs Method Syntax ===");

// --- QUERY SYNTAX (like SQL) ---
var csStudentsQuery =
    from s in students
    where s.Department == "Computer Science"
    orderby s.Name
    select new { s.Name, Average = s.Grades.Average() };

// --- METHOD SYNTAX (also called fluent syntax) ---
var csStudentsMethod = students
    .Where(s => s.Department == "Computer Science")
    .OrderBy(s => s.Name)
    .Select(s => new { s.Name, Average = s.Grades.Average() });

Console.WriteLine("CS Students (query syntax):");
foreach (var s in csStudentsQuery)
    Console.WriteLine($"  {s.Name,-10} avg: {s.Average:F1}");

Console.WriteLine("CS Students (method syntax — same result):");
foreach (var s in csStudentsMethod)
    Console.WriteLine($"  {s.Name,-10} avg: {s.Average:F1}");

// =============================================================================
// SECTION 3: Filtering — Where
// =============================================================================

Console.WriteLine("\n=== Where (Filtering) ===");

// Students with average grade above 85
var highAchievers = students
    .Where(s => s.Grades.Average() > 85)
    .ToList();

Console.WriteLine("High achievers (avg > 85):");
highAchievers.ForEach(s =>
    Console.WriteLine($"  {s.Name,-10} ({s.Department}) avg: {s.Grades.Average():F1}"));

// Multiple conditions
var topCS = students
    .Where(s => s.Department == "Computer Science" && s.Grades.Average() >= 80)
    .ToList();

Console.WriteLine($"\nTop CS students (avg >= 80): {string.Join(", ", topCS.Select(s => s.Name))}");

// =============================================================================
// SECTION 4: Projection — Select
// =============================================================================

Console.WriteLine("\n=== Select (Projection) ===");

// Project to anonymous type
var summaries = students
    .Select(s => new
    {
        s.Name,
        s.Department,
        Average    = Math.Round(s.Grades.Average(), 1),
        LetterGrade = GetLetterGrade(s.Grades.Average())
    });

foreach (var summary in summaries)
    Console.WriteLine($"  {summary.Name,-10} {summary.Department,-20} {summary.Average,5:F1}  {summary.LetterGrade}");

static string GetLetterGrade(double avg) => avg switch
{
    >= 90 => "A",
    >= 80 => "B",
    >= 70 => "C",
    >= 60 => "D",
    _     => "F"
};

// =============================================================================
// SECTION 5: Ordering — OrderBy, ThenBy
// =============================================================================

Console.WriteLine("\n=== OrderBy / ThenBy ===");

var sorted = students
    .OrderBy(s => s.Department)
    .ThenByDescending(s => s.Grades.Average())
    .Select(s => $"  {s.Department,-20} {s.Name,-10} avg:{s.Grades.Average():F1}");

foreach (var line in sorted)
    Console.WriteLine(line);

// =============================================================================
// SECTION 6: Grouping — GroupBy
// =============================================================================

Console.WriteLine("\n=== GroupBy ===");

var byDepartment = students.GroupBy(s => s.Department);

foreach (var group in byDepartment.OrderBy(g => g.Key))
{
    double deptAvg = group.Average(s => s.Grades.Average());
    Console.WriteLine($"\nDepartment: {group.Key}  (dept avg: {deptAvg:F1})");
    foreach (var s in group.OrderBy(s => s.Name))
        Console.WriteLine($"  {s.Name,-10} avg: {s.Grades.Average():F1}");
}

// =============================================================================
// SECTION 7: Aggregation — Count, Sum, Average, Min, Max
// =============================================================================

Console.WriteLine("\n=== Aggregation ===");

int   totalStudents  = students.Count();
int   csCount        = students.Count(s => s.Department == "Computer Science");
double overallAvg    = students.Average(s => s.Grades.Average());
double highestAvg    = students.Max(s => s.Grades.Average());
double lowestAvg     = students.Min(s => s.Grades.Average());
int   totalGrades    = students.Sum(s => s.Grades.Length);

Console.WriteLine($"Total students:    {totalStudents}");
Console.WriteLine($"CS students:       {csCount}");
Console.WriteLine($"Overall average:   {overallAvg:F1}");
Console.WriteLine($"Highest average:   {highestAvg:F1}");
Console.WriteLine($"Lowest average:    {lowestAvg:F1}");
Console.WriteLine($"Total grades logged: {totalGrades}");

// =============================================================================
// SECTION 8: Element operations — First, FirstOrDefault, Single, Any, All
// =============================================================================

Console.WriteLine("\n=== First, Any, All ===");

// First — throws InvalidOperationException if no match
Student topStudent = students.OrderByDescending(s => s.Grades.Average()).First();
Console.WriteLine($"Top student:       {topStudent.Name} ({topStudent.Grades.Average():F1})");

// FirstOrDefault — returns null if no match (safe)
Student? physicist = students.FirstOrDefault(s => s.Department == "Physics");
Console.WriteLine($"First physicist:   {physicist?.Name ?? "None found"}");

Student? astronomer = students.FirstOrDefault(s => s.Department == "Astronomy");
Console.WriteLine($"First astronomer:  {astronomer?.Name ?? "None found"}");

// Any — true if at least one element matches
bool hasFailingStudents = students.Any(s => s.Grades.Average() < 60);
Console.WriteLine($"Has failing students: {hasFailingStudents}");

// All — true if ALL elements match
bool allPassed = students.All(s => s.Grades.Average() >= 50);
Console.WriteLine($"All students passed: {allPassed}");

// Contains — check for a specific value in a sequence
var departments = students.Select(s => s.Department).Distinct();
Console.WriteLine($"Has Computer Science: {departments.Contains("Computer Science")}");

// =============================================================================
// SECTION 9: SelectMany — flatten nested collections
// Use when each element contains its own collection and you want one flat list.
// =============================================================================

Console.WriteLine("\n=== SelectMany (Flatten) ===");

// All individual grades as a single flat sequence
IEnumerable<int> allGrades = students.SelectMany(s => s.Grades);

Console.WriteLine($"Total grade entries: {allGrades.Count()}");
Console.WriteLine($"Min grade:           {allGrades.Min()}");
Console.WriteLine($"Max grade:           {allGrades.Max()}");
Console.WriteLine($"Mean of all grades:  {allGrades.Average():F1}");

// SelectMany with projection — pair each grade with the student's name
var gradeDetails = students
    .SelectMany(s => s.Grades, (student, grade) => new { student.Name, Grade = grade })
    .Where(g => g.Grade < 60)
    .OrderBy(g => g.Grade);

Console.WriteLine("Grades below 60:");
foreach (var g in gradeDetails)
    Console.WriteLine($"  {g.Name,-10} scored {g.Grade}");

// =============================================================================
// SECTION 10: Joining collections
// =============================================================================

Console.WriteLine("\n=== Join / GroupJoin ===");

var enrollments = new List<Enrollment>
{
    new(1, "CS101"), new(1, "MATH201"), new(2, "MATH201"),
    new(3, "CS101"), new(4, "PHYS101"), new(5, "MATH201"),
    new(6, "PHYS101"), new(7, "CS101"),
};

var courses = new List<Course>
{
    new("CS101",   "Introduction to Computer Science", 3),
    new("MATH201", "Calculus I",                       4),
    new("PHYS101", "Classical Physics",                3),
};

// Inner join — student enrolments joined with course details
var studentCourses =
    from e in enrollments
    join s in students on e.StudentId equals s.Id
    join c in courses  on e.CourseCode  equals c.Code
    orderby s.Name, c.Name
    select new { StudentName = s.Name, CourseName = c.Name, Credits = c.Credits };

Console.WriteLine("Student Course Enrollments:");
foreach (var sc in studentCourses)
    Console.WriteLine($"  {sc.StudentName,-10} → {sc.CourseName} ({sc.Credits} cr)");

// Group join — list courses with enrolled students under each
var coursesWithStudents =
    from c in courses
    join e in enrollments on c.Code equals e.CourseCode into enrolled
    select new
    {
        c.Name,
        Students = enrolled
            .Join(students, en => en.StudentId, s => s.Id, (_, s) => s.Name)
            .ToList()
    };

Console.WriteLine("\nCourses with enrolled students:");
foreach (var c in coursesWithStudents)
{
    Console.WriteLine($"  {c.Name}:");
    c.Students.ForEach(name => Console.WriteLine($"    - {name}"));
}

// =============================================================================
// SECTION 11: Deferred execution — LINQ is lazy
// LINQ queries are NOT executed when defined — they execute when iterated.
// This is called deferred execution.
// =============================================================================

Console.WriteLine("\n=== Deferred Execution ===");

// Define a query — nothing happens yet
var query = students.Where(s =>
{
    // This predicate runs ONLY when the query is iterated
    return s.Grades.Average() > 80;
});

// Add a student AFTER the query is defined
students.Add(new(8, "Henry", "Physics", new[] { 91, 93, 95, 88, 90 }));

// Now iterate — Henry is included because the query runs NOW
Console.WriteLine($"Students with avg > 80 (includes Henry): {query.Count()}");

// Force immediate execution to get a snapshot
var snapshot = students.Where(s => s.Grades.Average() > 80).ToList(); // .ToList() runs now
students.Add(new(9, "Ivy", "Mathematics", new[] { 85, 88, 90, 92, 87 }));
Console.WriteLine($"Snapshot count (Ivy excluded): {snapshot.Count}");

// =============================================================================
// SUPPORTING TYPES
// =============================================================================

record Student(int Id, string Name, string Department, int[] Grades);
record Enrollment(int StudentId, string CourseCode);
record Course(string Code, string Name, int Credits);

// =============================================================================
// Exercise:
// 1. Find the department with the highest average grade across all its students.
// 2. Find students whose LOWEST grade is still above 70 (consistently high performers).
// 3. Use SelectMany to build a flat list of (StudentName, Grade) tuples,
//    then group those by letter grade (A/B/C/D/F).
// 4. Write a LINQ query (using query syntax) that finds the top 3 students
//    by average grade, and projects to a leaderboard with rank numbers.
// 5. Challenge: given a list of words, use GroupBy to group them by their
//    first letter, then order the groups alphabetically and print each group.
// =============================================================================
