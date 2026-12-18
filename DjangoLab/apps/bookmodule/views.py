from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.db.models import Q, Count, Sum, Avg, Max, Min, F, FloatField, ExpressionWrapper, Subquery, OuterRef, Prefetch
from .models import Book, Address, Student, Publisher, Author, Address2, Student2, Gallery
from .forms import BookForm, StudentForm, Student2Form, GalleryForm

def index(request):
    return render(request, "bookmodule/index.html")

def list_books(request):
    return render(request, 'bookmodule/list_books.html')

def viewbook(request, bookId):
    return render(request, 'bookmodule/one_book.html')

def aboutus(request):
    return render(request, 'bookmodule/aboutus.html')

def links(request):
    return render(request, 'bookmodule/links.html')

def formatting(request):
    return render(request, 'bookmodule/formatting.html')

def listing(request):
    return render(request, 'bookmodule/listing.html')

def tables(request):
    return render(request, 'bookmodule/tables.html')

def __getBooksList():
    book1 = {'id': 12344321, 'title': 'Continuous Delivery', 'author': 'J.Humble and D. Farley'}
    book2 = {'id': 56788765, 'title': 'Reversing: Secrets of Reverse Engineering', 'author': 'E. Eilam'}
    book3 = {'id': 43211234, 'title': 'The Hundred-Page Machine Learning Book', 'author': 'Andriy Burkov'}
    return [book1, book2, book3]

def search(request):
    if request.method == "POST":
        string = request.POST.get('keyword').lower()
        isTitle = request.POST.get('option1')
        isAuthor = request.POST.get('option2')
        books = __getBooksList()
        newBooks = []
        for item in books:
            contained = False
            if isTitle and string in item['title'].lower(): contained = True
            if not contained and isAuthor and string in item['author'].lower(): contained = True
            if contained: newBooks.append(item)
        return render(request, 'bookmodule/bookList.html', {'books': newBooks})
    return render(request, 'bookmodule/search.html')

def simple_query(request):
    mybooks = Book.objects.filter(title__icontains='and')
    return render(request, 'bookmodule/bookList.html', {'books': mybooks})

def complex_query(request):
    mybooks = Book.objects.filter(author__isnull=False).filter(title__icontains='and').filter(edition__gte=2).exclude(price__lte=100)[:10]
    if len(mybooks) >= 1:
        return render(request, 'bookmodule/bookList.html', {'books': mybooks})
    else:
        return render(request, 'bookmodule/index.html')

def lab8_task1(request):
    books = Book.objects.filter(Q(price__lte=80))
    return render(request, 'bookmodule/lab8_books.html', {'books': books})

def lab8_task2(request):
    books = Book.objects.filter(Q(edition__gt=3) & (Q(title__icontains='qu') | Q(author__icontains='qu')))
    return render(request, 'bookmodule/lab8_books.html', {'books': books})

def lab8_task3(request):
    books = Book.objects.filter(~Q(edition__gt=3) & (~Q(title__icontains='qu') | ~Q(author__icontains='qu')))
    return render(request, 'bookmodule/lab8_books.html', {'books': books})

def lab8_task4(request):
    books = Book.objects.all().order_by('title')
    return render(request, 'bookmodule/lab8_books.html', {'books': books})

def lab8_task5(request):
    stats = Book.objects.aggregate(
        count=Count('id'),
        total=Sum('price'),
        avg=Avg('price'),
        max=Max('price'),
        min=Min('price')
    )
    return render(request, 'bookmodule/task5.html', {'stats': stats})

def lab8_task7(request):
    cities = Address.objects.annotate(student_count=Count('student'))
    return render(request, 'bookmodule/task7.html', {'cities': cities})

def lab9_task1(request):
    total_qty = Book.objects.aggregate(total=Sum('quantity'))['total'] or 1
    books = Book.objects.annotate(
        availability=ExpressionWrapper(
            F('quantity') * 100.0 / total_qty,
            output_field=FloatField()
        )
    )
    return render(request, 'bookmodule/lab9_task1.html', {'books': books, 'total_qty': total_qty})

def lab9_task2(request):
    publishers = Publisher.objects.annotate(total_stock=Sum('book__quantity'))
    return render(request, 'bookmodule/lab9_task2.html', {'publishers': publishers})

def lab9_task3(request):
    oldest_book = Book.objects.filter(publisher=OuterRef('pk')).order_by('pubdate')
    publishers = Publisher.objects.annotate(
        oldest_book_title=Subquery(oldest_book.values('title')[:1]),
        oldest_book_date=Min('book__pubdate')
    )
    return render(request, 'bookmodule/lab9_task3.html', {'publishers': publishers})

def lab9_task4(request):
    publishers = Publisher.objects.annotate(
        avg_price=Avg('book__price'),
        min_price=Min('book__price'),
        max_price=Max('book__price')
    )
    return render(request, 'bookmodule/lab9_task4.html', {'publishers': publishers})

def lab9_task5(request):
    high_rated = Book.objects.filter(rating__gte=4)
    publishers = Publisher.objects.annotate(
        high_rated_count=Count('book', filter=Q(book__rating__gte=4)),
        high_rated_qty=Sum('book__quantity', filter=Q(book__rating__gte=4))
    ).prefetch_related(Prefetch('book_set', queryset=high_rated, to_attr='high_rated_books'))
    return render(request, 'bookmodule/lab9_task5.html', {'publishers': publishers})

def lab9_task6(request):
    publishers = Publisher.objects.annotate(
        filtered_books_count=Count(
            'book',
            filter=Q(book__price__gt=50, book__quantity__lt=5, book__quantity__gte=1)
        )
    )
    return render(request, 'bookmodule/lab9_task6.html', {'publishers': publishers})

def lab9_part1_listbooks(request):
    books = Book.objects.all()
    return render(request, 'bookmodule/lab9_part1_listbooks.html', {'books': books})

def lab9_part1_addbook(request):
    if request.method == 'POST':
        title = request.POST.get('title')
        author = request.POST.get('author')
        price = request.POST.get('price')
        edition = request.POST.get('edition')
        Book.objects.create(title=title, author=author, price=price, edition=edition)
        return redirect('books.lab9_part1_listbooks')
    return render(request, 'bookmodule/lab9_part1_addbook.html')

def lab9_part1_editbook(request, id):
    book = Book.objects.get(id=id)
    if request.method == 'POST':
        book.title = request.POST.get('title')
        book.author = request.POST.get('author')
        book.price = request.POST.get('price')
        book.edition = request.POST.get('edition')
        book.save()
        return redirect('books.lab9_part1_listbooks')
    return render(request, 'bookmodule/lab9_part1_editbook.html', {'book': book})

def lab9_part1_deletebook(request, id):
    book = Book.objects.get(id=id)
    book.delete()
    return redirect('books.lab9_part1_listbooks')

def lab9_part2_listbooks(request):
    books = Book.objects.all()
    return render(request, 'bookmodule/lab9_part2_listbooks.html', {'books': books})

def lab9_part2_addbook(request):
    if request.method == 'POST':
        form = BookForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('books.lab9_part2_listbooks')
    else:
        form = BookForm()
    return render(request, 'bookmodule/lab9_part2_addbook.html', {'form': form})

def lab9_part2_editbook(request, id):
    book = Book.objects.get(id=id)
    if request.method == 'POST':
        form = BookForm(request.POST, instance=book)
        if form.is_valid():
            form.save()
            return redirect('books.lab9_part2_listbooks')
    else:
        form = BookForm(instance=book)
    return render(request, 'bookmodule/lab9_part2_editbook.html', {'form': form})

def lab9_part2_deletebook(request, id):
    book = Book.objects.get(id=id)
    book.delete()
    return redirect('books.lab9_part2_listbooks')

@login_required
def lab11_t1_list(request):
    students = Student.objects.all()
    return render(request, 'bookmodule/lab11_t1_list.html', {'students': students})

@login_required
def lab11_t1_add(request):
    if request.method == 'POST':
        form = StudentForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('books.lab11_t1_list')
    else:
        form = StudentForm()
    return render(request, 'bookmodule/lab11_t1_form.html', {'form': form})

@login_required
def lab11_t1_edit(request, id):
    student = Student.objects.get(id=id)
    if request.method == 'POST':
        form = StudentForm(request.POST, instance=student)
        if form.is_valid():
            form.save()
            return redirect('books.lab11_t1_list')
    else:
        form = StudentForm(instance=student)
    return render(request, 'bookmodule/lab11_t1_form.html', {'form': form})

@login_required
def lab11_t1_delete(request, id):
    student = Student.objects.get(id=id)
    student.delete()
    return redirect('books.lab11_t1_list')

@login_required
def lab11_t2_list(request):
    students = Student2.objects.all()
    return render(request, 'bookmodule/lab11_t2_list.html', {'students': students})

@login_required
def lab11_t2_add(request):
    if request.method == 'POST':
        form = Student2Form(request.POST)
        if form.is_valid():
            form.save()
            return redirect('books.lab11_t2_list')
    else:
        form = Student2Form()
    return render(request, 'bookmodule/lab11_t2_form.html', {'form': form})

@login_required
def lab11_t2_edit(request, id):
    student = Student2.objects.get(id=id)
    if request.method == 'POST':
        form = Student2Form(request.POST, instance=student)
        if form.is_valid():
            form.save()
            return redirect('books.lab11_t2_list')
    else:
        form = Student2Form(instance=student)
    return render(request, 'bookmodule/lab11_t2_form.html', {'form': form})

@login_required
def lab11_t2_delete(request, id):
    student = Student2.objects.get(id=id)
    student.delete()
    return redirect('books.lab11_t2_list')

@login_required
def lab11_t3_list(request):
    items = Gallery.objects.all()
    return render(request, 'bookmodule/lab11_t3_list.html', {'items': items})

@login_required
def lab11_t3_add(request):
    if request.method == 'POST':
        form = GalleryForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            return redirect('books.lab11_t3_list')
    else:
        form = GalleryForm()
    return render(request, 'bookmodule/lab11_t3_form.html', {'form': form})