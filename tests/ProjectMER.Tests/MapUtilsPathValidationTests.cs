using MER.Features;
using Xunit;

namespace ProjectMER.Tests;

public class MapUtilsPathValidationTests
{
	private readonly string _baseDir = Path.Combine(Path.GetTempPath(), "ProjectMER_UnitTests");

	[Theory]
	[InlineData("CoolMap")]
	[InlineData("map_with-dash.v2")]
	[InlineData("Arena 01")]
	public void GetValidatedPath_ValidName_ReturnsPathInsideBaseDir(string mapName)
	{
		string result = MapUtils.GetValidatedPath(_baseDir, mapName, ".yml");
		string expectedBase = Path.GetFullPath(_baseDir).TrimEnd(Path.DirectorySeparatorChar, Path.AltDirectorySeparatorChar)
			+ Path.DirectorySeparatorChar;

		Assert.StartsWith(expectedBase, result, StringComparison.OrdinalIgnoreCase);
		Assert.EndsWith($"{mapName}.yml", result, StringComparison.Ordinal);
	}

	[Theory]
	[InlineData("")]
	[InlineData("   ")]
	[InlineData("..")]
	[InlineData("../evil")]
	[InlineData("..\\evil")]
	[InlineData("sub/../evil")]
	[InlineData("a..b")]
	public void GetValidatedPath_InvalidOrTraversalName_Throws(string mapName)
	{
		Assert.ThrowsAny<Exception>(() => MapUtils.GetValidatedPath(_baseDir, mapName, ".yml"));
	}

	[Fact]
	public void GetValidatedPath_RootedPath_Throws()
	{
		string rooted = Path.GetFullPath(Path.Combine(_baseDir, "..", "outside"));
		Assert.ThrowsAny<Exception>(() => MapUtils.GetValidatedPath(_baseDir, rooted, ".yml"));
	}
}
