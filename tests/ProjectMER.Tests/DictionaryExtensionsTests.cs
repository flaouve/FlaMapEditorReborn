using MER.Features.Extensions;
using Xunit;

namespace ProjectMER.Tests;

public class DictionaryExtensionsTests
{
	[Fact]
	public void TryAdd_AddsNewMatchingValueAndRejectsDuplicateKey()
	{
		Dictionary<string, string> dict = new();

		Assert.True(dict.TryAdd<string, string, object>("k1", "v1"));
		Assert.False(dict.TryAdd<string, string, object>("k1", "v2"));
		Assert.Equal("v1", dict["k1"]);
	}

	[Fact]
	public void TryAdd_RejectsWrongType()
	{
		Dictionary<string, string> dict = new();

		Assert.False(dict.TryAdd<string, string, object>("k1", 123));
		Assert.Empty(dict);
	}

	[Fact]
	public void AddRange_CopiesAllEntries()
	{
		Dictionary<string, int> target = new() { ["a"] = 1 };
		Dictionary<string, int> source = new() { ["b"] = 2, ["c"] = 3 };

		target.AddRange(source);

		Assert.Equal(3, target.Count);
		Assert.Equal(2, target["b"]);
		Assert.Equal(3, target["c"]);
	}

	[Fact]
	public void AddRange_DuplicateKey_ThrowsArgumentException()
	{
		Dictionary<string, int> target = new() { ["a"] = 1 };
		Dictionary<string, int> source = new() { ["a"] = 2 };

		Assert.Throws<ArgumentException>(() => target.AddRange(source));
	}
}
