using MER.Features.Extensions;
using UnityEngine;
using Xunit;

namespace ProjectMER.Tests;

public class StructExtensionsTests
{
	[Fact]
	public void ToVector3_ParsesParenthesizedVector()
	{
		Vector3 result = "(1.5, -2.25, 3.0)".ToVector3();
		Assert.Equal(1.5f, result.x, 3);
		Assert.Equal(-2.25f, result.y, 3);
		Assert.Equal(3.0f, result.z, 3);
	}

	[Fact]
	public void ToVector3_ParsesCommaSeparatedWithoutParens()
	{
		Vector3 result = "10,20,30".ToVector3();
		Assert.Equal(new Vector3(10f, 20f, 30f), result);
	}

	[Theory]
	[InlineData("1.5", true, 1.5f)]
	[InlineData("1,5", true, 1.5f)]
	[InlineData("-42.25", true, -42.25f)]
	[InlineData("not_a_float", false, 0f)]
	public void TryParseToFloat_HandlesValidAndInvalidInputs(string input, bool expectedOk, float expectedValue)
	{
		bool ok = input.TryParseToFloat(out float result);
		Assert.Equal(expectedOk, ok);
		if (expectedOk)
			Assert.Equal(expectedValue, result, 3);
	}

	[Fact]
	public void TryGetVector_ValidStrings_ReturnsTrueAndVector()
	{
		bool ok = StructExtensions.TryGetVector("1", "2,5", "-3.5", out Vector3 vector);
		Assert.True(ok);
		Assert.Equal(1f, vector.x, 3);
		Assert.Equal(2.5f, vector.y, 3);
		Assert.Equal(-3.5f, vector.z, 3);
	}

	[Fact]
	public void TryGetVector_InvalidComponent_ReturnsFalseAndZero()
	{
		bool ok = StructExtensions.TryGetVector("1", "bad", "3", out Vector3 vector);
		Assert.False(ok);
		Assert.Equal(Vector3.zero, vector);
	}

	[Fact]
	public void GetColorFromString_RgbaColonFormat_NormalizesRgb()
	{
		Color color = "255:128:0:0.5".GetColorFromString();
		Assert.Equal(1f, color.r, 2);
		Assert.Equal(128f / 255f, color.g, 2);
		Assert.Equal(0f, color.b, 2);
		Assert.Equal(0.5f, color.a, 2);
	}
}
