from django.db import models


class Category(models.Model):
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = "Category"
        verbose_name_plural = "Categories"
        ordering = ["name"]


class Problem(models.Model):

    class Difficulty(models.TextChoices):
        EASY = "easy", "Easy"
        MEDIUM = "medium", "Medium"
        HARD = "hard", "Hard"

    category = models.ForeignKey(
        Category,
        on_delete=models.PROTECT,
        related_name="problems"
    )

    title = models.CharField(max_length=200)
    description = models.TextField()

    difficulty = models.CharField(
        max_length=10,
        choices=Difficulty.choices,
        default=Difficulty.EASY
    )

    input_description = models.TextField(blank=True)
    output_description = models.TextField(blank=True)
    constraints = models.TextField(blank=True)

    example_input = models.TextField(blank=True)
    example_output = models.TextField(blank=True)

    is_published = models.BooleanField(default=False)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.title

    class Meta:
        verbose_name = "Problem"
        verbose_name_plural = "Problems"
        ordering = ["title"]